"""Cooperative coroutine runtime.

A small, self-contained async runtime built on generator coroutines: futures,
a multi-threaded event loop, ``sleep`` and CSP-style channels. It is pure
infrastructure and deliberately knows nothing about tasks or the application.
"""

from src.runtime.channel import Channel
from src.runtime.coroutine import Coroutine
from src.runtime.errors import ClosedChannelError
from src.runtime.future import Future, FutureWithTime, FutureWithValue, State
from src.runtime.scheduler import (
    Scheduler,
    coroutine,
    entrypoint,
    run_in_loop,
    sleep,
)

# NOTE: the shared ``scheduler`` instance is intentionally *not* re-exported
# here. Doing so would shadow the ``src.runtime.scheduler`` submodule on the
# package object. Import it explicitly via ``from src.runtime.scheduler import
# scheduler``.

__all__ = [
    "Channel",
    "ClosedChannelError",
    "Coroutine",
    "Future",
    "FutureWithTime",
    "FutureWithValue",
    "Scheduler",
    "State",
    "coroutine",
    "entrypoint",
    "run_in_loop",
    "sleep",
]
