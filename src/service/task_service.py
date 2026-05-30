from threading import Lock

from loguru import logger

from src.runtime.channel import Channel
from src.runtime.scheduler import coroutine, scheduler
from src.service.interfaces import TaskSource


class TaskService:
    """Aggregates tasks from every registered source onto a single channel."""

    def __init__(self) -> None:
        """Create a service with no registered task sources."""
        self.task_sources: list[TaskSource] = []
        self._working_thread_count: int = 0
        self._lock = Lock()

    def add_task_source(self, task_source: TaskSource) -> None:
        """Register ``task_source`` so its tasks are included in the next run."""
        self.task_sources.append(task_source)

    def get_task_channel(self) -> Channel:
        """Spawn a producer coroutine per source and return their shared channel.

        Each valid source is drained on the scheduler concurrently, every task
        is pushed onto the returned :class:`Channel`, and the channel is closed
        once the last producer finishes.
        """
        channel = Channel()

        valid_sources = [
            source for source in self.task_sources if isinstance(source, TaskSource)
        ]
        for source in self.task_sources:
            if source not in valid_sources:
                logger.warning(f"Task source {source} is not a TaskSource")

        self._working_thread_count = len(valid_sources)
        if self._working_thread_count == 0:
            channel.close()
            return channel

        for task_source in valid_sources:

            @coroutine
            def get_task_from_source(task_source: TaskSource = task_source):
                """Drain one source into the channel, closing it when last to finish."""
                for task in task_source.get_tasks():
                    channel.send(task)

                with self._lock:
                    self._working_thread_count -= 1
                    if self._working_thread_count == 0:
                        channel.close()

            scheduler.run_coroutine(get_task_from_source())

        return channel
