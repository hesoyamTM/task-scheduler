import heapq
import os
import time
from datetime import datetime
from functools import wraps
from threading import Lock, Thread
from typing import Any, Callable, Generator, Optional

from loguru import logger

from src.runtime.coroutine import Coroutine
from src.runtime.future import Future, FutureWithTime, FutureWithValue


class Scheduler:
    """A cooperative, multi-threaded event loop for generator coroutines.

    Coroutines are plain generators that ``yield from`` :func:`sleep` (or any
    other :class:`Future`) to suspend themselves. The scheduler advances ready
    coroutines and wakes timed ones as their deadlines pass, running until no
    work remains or :meth:`stop` is called.
    """

    def __init__(self) -> None:
        """Create an idle scheduler with empty run, ready and sleeping queues."""
        self._ready_coroutines: list[Coroutine] = []
        self._ready_futures: list[FutureWithValue] = []
        self._sleeping: list[FutureWithTime] = []
        self._lock = Lock()
        self._in_flight: int = 0
        self._running: bool = False
        self._thread_count: int = os.cpu_count() or 1

    @property
    def is_running(self) -> bool:
        """``True`` while the event loop is active."""
        return self._running

    def call_later(self, delay: float, future: Future) -> None:
        """Resolve ``future`` after ``delay`` seconds have elapsed."""
        with self._lock:
            heapq.heappush(self._sleeping, FutureWithTime(future, delay))

    def call_soon(self, future: Future, result: Any) -> None:
        """Resolve ``future`` with ``result`` as soon as possible."""
        future_with_value = FutureWithValue(future, result)
        with self._lock:
            self._ready_futures.append(future_with_value)

    def run_coroutine(self, coro: Generator[Future, Any, Any]) -> Coroutine:
        """Schedule ``coro`` to run and return the awaitable :class:`Coroutine`."""
        coroutine = Coroutine(coro)
        with self._lock:
            self._ready_coroutines.append(coroutine)
        return coroutine

    def stop(self) -> None:
        """Ask the event loop to stop after the current iteration."""
        self._running = False

    def _next_unit(self) -> Optional[Callable[[], None]]:
        """Atomically claim one runnable unit of work, or stop the loop.

        Returns a zero-argument callable that performs the work, or ``None``
        when nothing is runnable right now. When nothing is runnable, nothing is
        in flight and no timer is pending, there is no way for new work to
        appear, so the loop is asked to stop.
        """
        now = datetime.now()
        with self._lock:
            if self._ready_futures:
                fv = self._ready_futures.pop(0)
                self._in_flight += 1
                return lambda: fv.future.set_result(fv.value)

            if self._ready_coroutines:
                coroutine = self._ready_coroutines.pop(0)
                self._in_flight += 1
                return coroutine.step

            if self._sleeping and self._sleeping[0].wake_up_time <= now:
                timed = heapq.heappop(self._sleeping)
                self._in_flight += 1
                return lambda: timed.future.set_result(None)

            if self._in_flight == 0 and not self._sleeping:
                self._running = False
            return None

    def _run_loop(self) -> None:
        """Worker thread body: claim and execute units until the loop stops."""
        while self._running:
            unit = self._next_unit()

            if unit is None:
                time.sleep(0.001)
                continue

            try:
                unit()
            finally:
                with self._lock:
                    self._in_flight -= 1

    def run(self) -> None:
        """Run the event loop until all coroutines and timers are exhausted."""
        self._in_flight = 0
        self._running = True
        logger.debug("Scheduler started")

        threads: list[Thread] = []

        for _ in range(self._thread_count):
            thread = Thread(target=self._run_loop, daemon=True)
            thread.start()
            threads.append(thread)

        for thread in threads:
            thread.join()

        self._running = False
        logger.debug("Scheduler stopped")


scheduler = Scheduler()
"""Process-wide :class:`Scheduler` shared by :func:`sleep`, channels and the
application entry point."""


def entrypoint(
    coro_func: Callable[..., Generator[Future, Any, Any]],
) -> Callable[..., None]:
    """Turn a coroutine function into a blocking program entry point.

    The decorated function schedules the coroutine on the global
    :data:`scheduler` and runs the event loop until it is exhausted::

        @entrypoint
        def main():
            yield from cli.run()

        if __name__ == "__main__":
            main()
    """

    @wraps(coro_func)
    def wrapper(*args: Any, **kwargs: Any) -> None:
        scheduler.run_coroutine(coro_func(*args, **kwargs))
        scheduler.run()

    return wrapper


def coroutine(
    func: Callable[..., Any],
) -> Callable[..., Generator[Future, Any, Any]]:
    """Wrap a plain function so it runs as a coroutine inside the loop.

    Calling the wrapped function does **not** execute its body immediately; it
    only creates a generator. The body of ``func`` runs only once the scheduler
    advances the coroutine in the event loop::

        @coroutine
        def heavy():
            return compute()

        scheduler.run_coroutine(heavy())  # runs inside the loop
    """

    @wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Generator[Future, Any, Any]:
        return func(*args, **kwargs)
        yield

    return wrapper


def run_in_loop(func: Callable[..., Any], *args: Any, **kwargs: Any) -> Coroutine:
    """Schedule a plain function to run inside the event loop.

    Returns the :class:`Coroutine` (itself a :class:`Future`) so other
    coroutines can ``yield from`` it to await ``func``'s return value.
    """

    def _coro() -> Generator[Future, Any, Any]:
        return func(*args, **kwargs)
        yield

    return scheduler.run_coroutine(_coro())


def sleep(delay: float) -> Generator[Future, Any, None]:
    """Suspend the current coroutine for ``delay`` seconds.

    Usage::

        def job():
            yield from sleep(1)
    """
    future = Future()
    scheduler.call_later(delay, future)
    yield from future
