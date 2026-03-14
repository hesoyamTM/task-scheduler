from typing import Iterator, Protocol, runtime_checkable
from src.models.task import Task


@runtime_checkable
class TaskSource(Protocol):
    """A source of tasks"""

    def get_tasks(self) -> Iterator[Task]:
        """Get tasks from the source"""
        ...
