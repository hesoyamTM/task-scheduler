from __future__ import annotations

from datetime import datetime, timedelta
from enum import Enum
from typing import Any, Callable


class State(Enum):
    """Lifecycle states of a :class:`Future`."""

    PENDING = "pending"
    RUNNING = "running"
    DONE = "done"


class Future:
    """A placeholder for a value that will be available at some later point.

    A :class:`Future` is driven by the scheduler: a coroutine yields it to
    suspend itself, and resumes once :meth:`set_result` has been called.
    """

    def __init__(self) -> None:
        """Create a fresh, unresolved future in the ``RUNNING`` state."""
        self.result: Any = None
        self.state: State = State.RUNNING
        self._callbacks: list[Callable[["Future"], Any]] = []

    def __iter__(self):
        """Yield ``self`` until the future is resolved, then return its result.

        This is what lets a coroutine ``yield from`` a future to await it.
        """
        if self.state is not State.DONE:
            yield self
        return self.result

    __await__ = __iter__

    def add_done_callback(self, callback: Callable[["Future"], Any]) -> None:
        """Register ``callback`` to run when the future is resolved.

        If the future is already resolved the callback fires immediately.
        """
        if self.state is State.DONE:
            callback(self)
        else:
            self._callbacks.append(callback)

    def set_result(self, result: Any) -> None:
        """Resolve the future with ``result`` and fire all done callbacks."""
        self.state = State.DONE
        self.result = result
        callbacks, self._callbacks = self._callbacks, []
        for callback in callbacks:
            callback(self)


class FutureWithValue:
    """Pairs a :class:`Future` with the value it should be resolved with.

    Used by the scheduler to queue an immediate resolution: the loop pops the
    pair and calls ``future.set_result(value)`` on its next iteration.
    """

    def __init__(self, future: Future, value: Any) -> None:
        """Store the ``future`` to resolve and the ``value`` to resolve it with."""
        self.future = future
        self.value = value


class FutureWithTime:
    """A future scheduled to resolve once a wall-clock deadline has passed.

    Wraps a plain :class:`Future` together with the time at which it should be
    woken up. Ordered by deadline so it can live in a min-heap.
    """

    def __init__(self, future: Future, delay: float) -> None:
        """Wrap ``future`` and compute its wake-up time ``delay`` seconds ahead."""
        self.future = future
        self.wake_up_time: datetime = datetime.now() + timedelta(seconds=delay)

    def __lt__(self, other: "FutureWithTime") -> bool:
        """Order by wake-up time so the soonest deadline sorts first in a heap."""
        return self.wake_up_time < other.wake_up_time
