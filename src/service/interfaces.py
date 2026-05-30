from typing import Iterator, Protocol, runtime_checkable

from src.models.task import Task


@runtime_checkable
class TaskSource(Protocol):
    """Protocol implemented by every task source adapter.

    Any object exposing a :meth:`get_tasks` method that yields :class:`Task`
    instances satisfies this protocol and can be registered with the
    :class:`~src.service.task_service.TaskService`.
    """

    def get_tasks(self) -> Iterator[Task]:
        """Yield the tasks provided by this source."""
        ...
