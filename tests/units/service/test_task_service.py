import uuid

import pytest

from src.service.task_service import TaskService
from src.service.interfaces import TaskSource
from src.models.task import Task


def make_task(**kwargs):
    defaults = {
        "task_id": uuid.uuid4(),
        "description": "Test task",
        "priority": 3,
    }
    defaults.update(kwargs)
    return Task(**defaults)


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
        source1 = MockTaskSource()
        source2 = MockTaskSource()

        service.add_task_source(source1)
        service.add_task_source(source2)

        assert len(service.task_sources) == 2


class TestTaskServiceGetTasks:
    def test_get_tasks_no_sources_returns_empty_list(self):
        service = TaskService()

        result = service.get_tasks()

        assert result == []

    def test_get_tasks_single_source_returns_all_tasks(self):
        tasks = [make_task(), make_task()]
        source = MockTaskSource(tasks)
        service = TaskService()
        service.add_task_source(source)

        result = service.get_tasks()

        assert len(result) == 2
        assert result == tasks

    def test_get_tasks_multiple_sources_merges_tasks(self):
        task1 = make_task(description="Source one")
        task2 = make_task(description="Source two")
        source1 = MockTaskSource([task1])
        source2 = MockTaskSource([task2])
        service = TaskService()
        service.add_task_source(source1)
        service.add_task_source(source2)

        result = service.get_tasks()

        assert len(result) == 2
        assert task1 in result
        assert task2 in result

    def test_get_tasks_empty_source_returns_empty(self):
        source = MockTaskSource([])
        service = TaskService()
        service.add_task_source(source)

        result = service.get_tasks()

        assert result == []

    def test_get_tasks_skips_invalid_source(self):
        invalid_source = NotATaskSource()
        service = TaskService()
        service.task_sources.append(invalid_source)  # type: ignore[attr-defined]

        result = service.get_tasks()

        assert result == []

    def test_get_tasks_skips_invalid_but_uses_valid_source(self):
        task = make_task()
        valid_source = MockTaskSource([task])
        invalid_source = NotATaskSource()
        service = TaskService()
        service.task_sources.append(invalid_source)  # type: ignore[attr-defined]
        service.add_task_source(valid_source)

        result = service.get_tasks()

        assert len(result) == 1
        assert result[0] is task

    def test_get_tasks_source_with_many_tasks(self):
        tasks = [make_task() for _ in range(100)]
        source = MockTaskSource(tasks)
        service = TaskService()
        service.add_task_source(source)

        result = service.get_tasks()

        assert len(result) == 100
