import uuid
import pytest
from src.adapters.generator import GeneratorTaskSource
from src.models.task import Task


class TestGeneratorTaskSourceInit:
    def test_stores_task_count(self):
        source = GeneratorTaskSource(5)

        assert source.task_count == 5

    def test_stores_zero_task_count(self):
        source = GeneratorTaskSource(0)

        assert source.task_count == 0


class TestGeneratorTaskSourceGetTasks:
    def test_generates_correct_number_of_tasks(self):
        source = GeneratorTaskSource(5)
        result = list(source.get_tasks())

        assert len(result) == 5

    def test_generates_zero_tasks(self):
        source = GeneratorTaskSource(0)
        result = list(source.get_tasks())

        assert result == []

    def test_generates_single_task(self):
        source = GeneratorTaskSource(1)
        result = list(source.get_tasks())

        assert len(result) == 1

    def test_each_result_is_task_instance(self):
        source = GeneratorTaskSource(3)
        result = list(source.get_tasks())

        for task in result:
            assert isinstance(task, Task)

    def test_each_task_has_uuid_id(self):
        source = GeneratorTaskSource(3)
        result = list(source.get_tasks())

        for task in result:
            assert isinstance(task.id, uuid.UUID)

    def test_each_task_has_unique_id(self):
        source = GeneratorTaskSource(10)
        result = list(source.get_tasks())
        ids = [task.id for task in result]

        assert len(set(ids)) == 10

    def test_each_task_has_payload(self):
        source = GeneratorTaskSource(3)
        result = list(source.get_tasks())

        for task in result:
            assert isinstance(task.payload, dict)
            assert len(task.payload) > 0

    def test_get_tasks_is_iterator(self):
        source = GeneratorTaskSource(3)
        result = source.get_tasks()

        assert hasattr(result, "__iter__")
        assert hasattr(result, "__next__")

    def test_generates_large_count(self):
        source = GeneratorTaskSource(1000)
        result = list(source.get_tasks())

        assert len(result) == 1000
