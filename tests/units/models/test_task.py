import uuid
import pytest
from src.models.task import Task


class TestTask:
    """Unit tests for the Task model"""

    def test_task_creation_with_valid_data(self):
        task_id = uuid.uuid4()
        payload = {"key": "value"}

        task = Task(id=task_id, payload=payload)

        assert task.id == task_id
        assert task.payload == payload

    def test_task_creation_with_empty_payload(self):
        task_id = uuid.uuid4()

        task = Task(id=task_id, payload={})

        assert task.id == task_id
        assert task.payload == {}

    def test_task_creation_with_complex_payload(self):
        task_id = uuid.uuid4()
        payload = {
            "name": "complex task",
            "priority": 1,
            "tags": ["urgent", "backend"],
            "meta": {"created_by": "system"},
        }

        task = Task(id=task_id, payload=payload)

        assert task.payload["name"] == "complex task"
        assert task.payload["tags"] == ["urgent", "backend"]
        assert task.payload["meta"]["created_by"] == "system"
