import uuid

from src.models.task import Task
from src.runtime.channel import Channel
from src.runtime.errors import ClosedChannelError
from src.runtime.scheduler import scheduler
from src.service.task_service import TaskService


def make_task(**kwargs):
    defaults = {
        "task_id": uuid.uuid4(),
        "description": "Test task",
        "priority": 3,
    }
    defaults.update(kwargs)
    return Task(**defaults)


def collect(channel: Channel) -> list[Task]:
    """Run the scheduler and gather every task pushed onto ``channel``."""
    collected: list[Task] = []

    def consumer():
        try:
            while True:
                collected.append((yield from channel.receive()))
        except ClosedChannelError:
            pass

    scheduler.run_coroutine(consumer())
    scheduler.run()
    return collected


class MockTaskSource:
    def __init__(self, tasks=None):
        self._tasks = tasks or []

    def get_tasks(self):
        return iter(self._tasks)


class NotATaskSource:
    def fetch(self):
        return []


class TestTaskServiceInit:
    def test_initial_task_sources_is_empty(self):
        service = TaskService()

        assert service.task_sources == []


class TestTaskServiceAddTaskSource:
    def test_add_single_task_source(self):
        service = TaskService()
        source = MockTaskSource()

        service.add_task_source(source)

        assert len(service.task_sources) == 1
        assert service.task_sources[0] is source

    def test_add_multiple_task_sources(self):
        service = TaskService()

        service.add_task_source(MockTaskSource())
        service.add_task_source(MockTaskSource())

        assert len(service.task_sources) == 2


class TestTaskServiceGetTaskChannel:
    def test_returns_a_channel(self):
        service = TaskService()

        assert isinstance(service.get_task_channel(), Channel)

    def test_no_sources_yields_no_tasks(self):
        service = TaskService()

        assert collect(service.get_task_channel()) == []

    def test_single_source_streams_all_tasks(self):
        tasks = [make_task(), make_task()]
        service = TaskService()
        service.add_task_source(MockTaskSource(tasks))

        result = collect(service.get_task_channel())

        assert len(result) == 2
        assert set(result) == set(tasks)

    def test_multiple_sources_are_merged(self):
        task1 = make_task(description="Source one")
        task2 = make_task(description="Source two")
        service = TaskService()
        service.add_task_source(MockTaskSource([task1]))
        service.add_task_source(MockTaskSource([task2]))

        result = collect(service.get_task_channel())

        assert len(result) == 2
        assert task1 in result
        assert task2 in result

    def test_empty_source_yields_nothing(self):
        service = TaskService()
        service.add_task_source(MockTaskSource([]))

        assert collect(service.get_task_channel()) == []

    def test_invalid_source_is_skipped(self):
        service = TaskService()
        service.task_sources.append(NotATaskSource())  # type: ignore[arg-type]

        assert collect(service.get_task_channel()) == []

    def test_invalid_source_skipped_but_valid_used(self):
        task = make_task()
        service = TaskService()
        service.task_sources.append(NotATaskSource())  # type: ignore[arg-type]
        service.add_task_source(MockTaskSource([task]))

        result = collect(service.get_task_channel())

        assert result == [task]

    def test_source_with_many_tasks(self):
        tasks = [make_task() for _ in range(100)]
        service = TaskService()
        service.add_task_source(MockTaskSource(tasks))

        result = collect(service.get_task_channel())

        assert len(result) == 100
