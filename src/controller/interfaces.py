from typing import Protocol, runtime_checkable

from src.runtime.channel import Channel


@runtime_checkable
class TaskServiceProtocol(Protocol):
    """The view of the task service that the controller layer depends on."""

    def get_task_channel(self) -> Channel:
        """Return a channel that streams tasks aggregated from every source."""
        ...
