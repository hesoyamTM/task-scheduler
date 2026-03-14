from typing import Protocol, runtime_checkable


@runtime_checkable
class TaskService(Protocol):
    def get_tasks(self) -> list[dict]:
        """Get tasks"""
        ...
