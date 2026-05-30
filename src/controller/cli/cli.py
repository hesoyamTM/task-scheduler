from typing import Any, Generator

from loguru import logger

from src.controller.interfaces import TaskServiceProtocol
from src.models.task import Task
from src.runtime.channel import Channel
from src.runtime.errors import ClosedChannelError
from src.runtime.future import Future


class CLI:
    """Command-line presenter that streams aggregated tasks to stdout."""

    def __init__(self, task_service: TaskServiceProtocol) -> None:
        """Store the ``task_service`` whose tasks this CLI will print."""
        self.task_service: TaskServiceProtocol = task_service

    def run(self) -> Generator[Future, Any, None]:
        """Print each task as it arrives, stopping when the channel closes."""
        print("Running CLI")

        try:
            task_channel: Channel = self.task_service.get_task_channel()

            while True:
                task: Task = yield from task_channel.receive()
                print(task)
        except ClosedChannelError:
            print("Channel closed")
        except Exception as e:
            logger.error(e)
