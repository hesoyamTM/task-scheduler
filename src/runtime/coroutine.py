from typing import Any, Generator, Optional

from loguru import logger

from src.runtime.future import Future


class Coroutine(Future):
    """Drives a generator-based coroutine to completion.

    A :class:`Coroutine` is itself a :class:`Future`, so other coroutines can
    await it. Each call to :meth:`step` advances the underlying generator until
    it yields a future, then arranges to be resumed once that future resolves.
    """

    def __init__(self, coro: Generator[Future, Any, Any]) -> None:
        """Wrap the generator ``coro`` that this coroutine will drive."""
        super().__init__()
        self.coro = coro
        self.current_future: Optional[Future] = None

    def step(self) -> None:
        """Advance the coroutine by one suspension point.

        Sends control into the generator until it yields the next future. When
        the generator is exhausted, the coroutine resolves itself with the
        generator's return value.
        """
        try:
            future = self.coro.send(self.result)
        except StopIteration as exc:
            self.set_result(exc.value)
            return
        except Exception:
            logger.exception("Coroutine raised an unhandled exception")
            self.set_result(None)
            return

        self.current_future = future
        future.add_done_callback(self._wake_up)

    def _wake_up(self, future: Future) -> None:
        """Resume the coroutine once the awaited future has resolved."""
        self.result = future.result
        self.step()
