import uuid
from datetime import datetime, timezone

import pytest

from src.models.task import Task, TaskStatus
from src.models.exceptions import TaskValidationError, TaskStatusTransitionError
from src.models.descriptors import ValidatedString, BoundedInteger, TaskInfoDescriptor


class TestTaskCreation:
    def test_creates_with_valid_data(self):
        task_id = uuid.uuid4()
        task = Task(task_id=task_id, description="Test task", priority=3)

        assert task.id == task_id
        assert task.description == "Test task"
        assert task.priority == 3
        assert task.status == TaskStatus.PENDING

    def test_creates_with_custom_status(self):
        task = Task(
            task_id=uuid.uuid4(),
            description="Test",
            priority=1,
            status=TaskStatus.IN_PROGRESS,
        )

        assert task.status == TaskStatus.IN_PROGRESS

    def test_sets_created_at_on_init(self):
        before = datetime.now(timezone.utc)
        task = Task(task_id=uuid.uuid4(), description="Test", priority=1)
        after = datetime.now(timezone.utc)

        assert before <= task.created_at <= after

    def test_rejects_non_uuid_id(self):
        with pytest.raises(TaskValidationError, match="expected UUID"):
            Task(task_id="not-a-uuid", description="Test", priority=1)  # type: ignore[arg-type]

    def test_rejects_non_task_status(self):
        with pytest.raises(TaskValidationError, match="expected TaskStatus"):
            Task(task_id=uuid.uuid4(), description="Test", priority=1, status="pending")  # type: ignore[arg-type]


class TestDescriptionDescriptor:
    def test_rejects_empty_description(self):
        with pytest.raises(TaskValidationError, match="length must be at least"):
            Task(task_id=uuid.uuid4(), description="", priority=1)

    def test_rejects_non_string_description(self):
        with pytest.raises(TaskValidationError, match="expected str"):
            Task(task_id=uuid.uuid4(), description=123, priority=1)  # type: ignore[arg-type]

    def test_rejects_too_long_description(self):
        with pytest.raises(TaskValidationError, match="length must be at most"):
            Task(task_id=uuid.uuid4(), description="x" * 501, priority=1)

    def test_accepts_max_length_description(self):
        task = Task(task_id=uuid.uuid4(), description="x" * 500, priority=1)
        assert len(task.description) == 500

    def test_updates_description(self):
        task = Task(task_id=uuid.uuid4(), description="Old", priority=1)
        task.description = "New"

        assert task.description == "New"

    def test_rejects_delete_description(self):
        task = Task(task_id=uuid.uuid4(), description="Test", priority=1)
        with pytest.raises(TaskValidationError, match="cannot be deleted"):
            del task.description

    def test_class_access_returns_descriptor(self):
        assert isinstance(Task.description, ValidatedString)


class TestPriorityDescriptor:
    def test_rejects_priority_below_min(self):
        with pytest.raises(TaskValidationError, match="must be between 1 and 5"):
            Task(task_id=uuid.uuid4(), description="Test", priority=0)

    def test_rejects_priority_above_max(self):
        with pytest.raises(TaskValidationError, match="must be between 1 and 5"):
            Task(task_id=uuid.uuid4(), description="Test", priority=6)

    def test_rejects_non_int_priority(self):
        with pytest.raises(TaskValidationError, match="expected int"):
            Task(task_id=uuid.uuid4(), description="Test", priority="high")  # type: ignore[arg-type]

    def test_rejects_bool_priority(self):
        with pytest.raises(TaskValidationError, match="expected int"):
            Task(task_id=uuid.uuid4(), description="Test", priority=True)

    def test_accepts_boundary_values(self):
        task1 = Task(task_id=uuid.uuid4(), description="Test", priority=1)
        task5 = Task(task_id=uuid.uuid4(), description="Test", priority=5)

        assert task1.priority == 1
        assert task5.priority == 5

    def test_updates_priority(self):
        task = Task(task_id=uuid.uuid4(), description="Test", priority=1)
        task.priority = 5

        assert task.priority == 5

    def test_rejects_delete_priority(self):
        task = Task(task_id=uuid.uuid4(), description="Test", priority=1)
        with pytest.raises(TaskValidationError, match="cannot be deleted"):
            del task.priority

    def test_class_access_returns_descriptor(self):
        assert isinstance(Task.priority, BoundedInteger)


class TestStatusProperty:
    def test_pending_to_in_progress(self):
        task = Task(task_id=uuid.uuid4(), description="Test", priority=1)
        task.status = TaskStatus.IN_PROGRESS

        assert task.status == TaskStatus.IN_PROGRESS

    def test_pending_to_cancelled(self):
        task = Task(task_id=uuid.uuid4(), description="Test", priority=1)
        task.status = TaskStatus.CANCELLED

        assert task.status == TaskStatus.CANCELLED

    def test_in_progress_to_completed(self):
        task = Task(
            task_id=uuid.uuid4(),
            description="Test",
            priority=1,
            status=TaskStatus.IN_PROGRESS,
        )
        task.status = TaskStatus.COMPLETED

        assert task.status == TaskStatus.COMPLETED

    def test_in_progress_to_cancelled(self):
        task = Task(
            task_id=uuid.uuid4(),
            description="Test",
            priority=1,
            status=TaskStatus.IN_PROGRESS,
        )
        task.status = TaskStatus.CANCELLED

        assert task.status == TaskStatus.CANCELLED

    def test_rejects_completed_to_pending(self):
        task = Task(
            task_id=uuid.uuid4(),
            description="Test",
            priority=1,
            status=TaskStatus.IN_PROGRESS,
        )
        task.status = TaskStatus.COMPLETED

        with pytest.raises(TaskStatusTransitionError, match="not allowed"):
            task.status = TaskStatus.PENDING

    def test_rejects_cancelled_to_any(self):
        task = Task(task_id=uuid.uuid4(), description="Test", priority=1)
        task.status = TaskStatus.CANCELLED

        with pytest.raises(TaskStatusTransitionError):
            task.status = TaskStatus.PENDING

    def test_rejects_pending_to_completed(self):
        task = Task(task_id=uuid.uuid4(), description="Test", priority=1)

        with pytest.raises(TaskStatusTransitionError, match="not allowed"):
            task.status = TaskStatus.COMPLETED

    def test_rejects_non_task_status_value(self):
        task = Task(task_id=uuid.uuid4(), description="Test", priority=1)

        with pytest.raises(TaskValidationError, match="expected TaskStatus"):
            task.status = "in_progress"  # type: ignore[assignment]


class TestReadOnlyProperties:
    def test_id_is_readonly(self):
        task = Task(task_id=uuid.uuid4(), description="Test", priority=1)
        with pytest.raises(AttributeError):
            task.id = uuid.uuid4()  # type: ignore[assignment]

    def test_created_at_is_readonly(self):
        task = Task(task_id=uuid.uuid4(), description="Test", priority=1)
        with pytest.raises(AttributeError):
            task.created_at = datetime.now(timezone.utc)  # type: ignore[assignment]


class TestIsReadyProperty:
    def test_ready_when_pending(self):
        task = Task(task_id=uuid.uuid4(), description="Test", priority=1)

        assert task.is_ready is True

    def test_not_ready_when_in_progress(self):
        task = Task(
            task_id=uuid.uuid4(),
            description="Test",
            priority=1,
            status=TaskStatus.IN_PROGRESS,
        )

        assert task.is_ready is False

    def test_not_ready_when_completed(self):
        task = Task(
            task_id=uuid.uuid4(),
            description="Test",
            priority=1,
            status=TaskStatus.IN_PROGRESS,
        )
        task.status = TaskStatus.COMPLETED

        assert task.is_ready is False

    def test_not_ready_when_cancelled(self):
        task = Task(task_id=uuid.uuid4(), description="Test", priority=1)
        task.status = TaskStatus.CANCELLED

        assert task.is_ready is False


class TestNonDataDescriptor:
    def test_info_returns_formatted_string(self):
        task = Task(task_id=uuid.uuid4(), description="Deploy app", priority=2)

        assert task.info == "[pending] Deploy app (priority=2) (payload=None)"

    def test_info_reflects_status_change(self):
        task = Task(task_id=uuid.uuid4(), description="Deploy app", priority=2)
        task.status = TaskStatus.IN_PROGRESS

        assert task.info == "[in_progress] Deploy app (priority=2) (payload=None)"

    def test_info_can_be_overridden_on_instance(self):
        task = Task(task_id=uuid.uuid4(), description="Deploy app", priority=2)
        task.__dict__["info"] = "custom info"

        assert task.info == "custom info"

    def test_class_access_returns_descriptor(self):
        assert isinstance(Task.__dict__["info"], TaskInfoDescriptor)


class TestStrRepr:
    def test_str(self):
        task_id = uuid.uuid4()
        task = Task(task_id=task_id, description="Test", priority=3)
        result = str(task)

        assert str(task_id) in result
        assert "Test" in result
        assert "pending" in result

    def test_repr(self):
        task = Task(task_id=uuid.uuid4(), description="Test", priority=3)
        result = repr(task)

        assert "Task(" in result
        assert "Test" in result
