from threading import Lock
from typing import Any, Generator, Optional

from src.runtime.errors import ClosedChannelError
from src.runtime.future import Future
from src.runtime.scheduler import scheduler

_NOTHING = object()
_CLOSED = object()


class Channel:
    """A coroutine-safe, unbounded queue for passing values between coroutines.

    Producers call :meth:`send` and consumers ``yield from`` :meth:`receive`.
    A receiver with no value available suspends until a value is sent; once the
    channel is :meth:`close`\\ d, pending and future receivers raise
    :class:`~src.runtime.errors.ClosedChannelError`.
    """

    def __init__(self) -> None:
        """Create an empty, open channel."""
        self.queue: list[Any] = []
        self.future_queue: FutureQueue = FutureQueue()
        self.closed: bool = False
        self._lock = Lock()

    def send(self, value: Any) -> None:
        """Deliver ``value`` to a waiting receiver, or buffer it for later.

        Raises :class:`ClosedChannelError` if the channel is already closed.
        """
        if self.closed:
            raise ClosedChannelError()

        with self._lock:
            future = self.future_queue.pop()
            if future is None:
                self.queue.append(value)

        if future is not None:
            future.set_result(value)

    def receive(self) -> Generator[Future, Any, Any]:
        """Return the next value from the channel, suspending until one exists.

        Raises :class:`ClosedChannelError` once the channel is closed and
        drained.
        """
        future = Future()
        immediate_value: Any = _NOTHING

        with self._lock:
            if self.queue:
                immediate_value = self.queue.pop(0)
            elif self.closed:
                raise ClosedChannelError()
            else:
                self.future_queue.push(future)

        if immediate_value is not _NOTHING:
            scheduler.call_soon(future, immediate_value)

        value = yield from future
        if value is _CLOSED:
            raise ClosedChannelError()
        return value

    def close(self) -> None:
        """Close the channel and wake every pending receiver with an error."""
        with self._lock:
            self.closed = True
            waiters: list[Future] = []
            while True:
                future = self.future_queue.pop()
                if future is None:
                    break
                waiters.append(future)

        for future in waiters:
            future.set_result(_CLOSED)


class FutureQueue:
    """A FIFO linked list of futures awaiting values on a :class:`Channel`."""

    def __init__(self) -> None:
        """Create an empty queue."""
        self.head: Optional[FutureNode] = None
        self.tail: Optional[FutureNode] = None

    def push(self, future: Future) -> None:
        """Append ``future`` to the back of the queue."""
        future_node = FutureNode(future)

        if self.head is None:
            self.head = future_node
            self.tail = future_node
        else:
            self.tail.next = future_node  # type: ignore
            self.tail = future_node

    def pop(self) -> Optional[Future]:
        """Remove and return the front future, or ``None`` if the queue is empty."""
        if self.head is None:
            return None
        else:
            future_node = self.head
            self.head = future_node.next
            return future_node.future


class FutureNode:
    """A single node in a :class:`FutureQueue`."""

    def __init__(self, future: Future) -> None:
        """Hold ``future`` and a link to the next node."""
        self.future = future
        self.next: Optional[FutureNode] = None
