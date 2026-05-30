import uuid
from datetime import datetime, timezone
from typing import Optional, Any
from enum import Enum

from src.models.descriptors import BoundedInteger, TaskInfoDescriptor, ValidatedString
from src.models.exceptions import TaskStatusTransitionError, TaskValidationError


class TaskStatus(Enum):
    """Lifecycle states of a task."""

    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


_ALLOWED_TRANSITIONS: dict[TaskStatus, set[TaskStatus]] = {
    TaskStatus.PENDING: {TaskStatus.IN_PROGRESS, TaskStatus.CANCELLED},
    TaskStatus.IN_PROGRESS: {TaskStatus.COMPLETED, TaskStatus.CANCELLED},
    TaskStatus.COMPLETED: set(),
    TaskStatus.CANCELLED: set(),
}


class Task:
    """Domain model representing a schedulable unit of work"""

    description = ValidatedString(min_length=1, max_length=500)
    priority = BoundedInteger(min_value=1, max_value=5)
    info = TaskInfoDescriptor()

    def __init__(
        self,
        task_id: uuid.UUID,
        description: str,
        priority: int,
        payload: Optional[dict] = None,
        status: TaskStatus = TaskStatus.PENDING,
    ) -> None:
        """Create a new Task"""
        if not isinstance(task_id, uuid.UUID):
            raise TaskValidationError(
                f"task_id: expected UUID, got {type(task_id).__name__}"
            )
        if not isinstance(status, TaskStatus):
            raise TaskValidationError(
                f"status: expected TaskStatus, got {type(status).__name__}"
            )
        self._id = task_id
        self.description = description
        self.priority = priority
        self._status = status
        self._created_at = datetime.now(timezone.utc)
        self._payload = payload

    @property
    def payload(self) -> Optional[dict]:
        """Additional information about the task. Read-only"""
        return self._payload

    @property
    def id(self) -> uuid.UUID:
        """Unique identifier of the task. Read-only"""
        return self._id

    @property
    def status(self) -> TaskStatus:
        """Current lifecycle state of the task"""
        return self._status

    @status.setter
    def status(self, value: TaskStatus) -> None:
        """Transition to a new status"""
        if not isinstance(value, TaskStatus):
            raise TaskValidationError(
                f"status: expected TaskStatus, got {type(value).__name__}"
            )
        if value not in _ALLOWED_TRANSITIONS[self._status]:
            raise TaskStatusTransitionError(
                f"transition from {self._status.value} to {value.value} is not allowed"
            )
        self._status = value

    @property
    def created_at(self) -> datetime:
        """UTC timestamp of when the task was created. Read-only"""
        return self._created_at

    @property
    def is_ready(self) -> bool:
        """``True`` if the task is in ``PENDING`` state and can be started"""
        return self._status == TaskStatus.PENDING

    def __str__(self) -> str:
        """Return a readable, single-line description of the task."""
        return (
            f"Task(id={self._id}, description={self.description!r}, "
            f"priority={self.priority}, status={self._status.value}) "
            f"payload={self.payload!r}"
        )

    def __repr__(self) -> str:
        """Return an unambiguous representation of the task for debugging."""
        return (
            f"Task(task_id={self._id!r}, description={self.description!r}, "
            f"priority={self.priority!r}, status={self._status!r}) "
            f"payload={self.payload!r}"
        )
