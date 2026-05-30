from typing import Callable, Any
from enum import Enum
from datetime import datetime, timedelta


class State(Enum):
    PENDING = 0
    RUNNING = 1
    DONE = 2


class Future:
    def __init__(self):
        self.result: Any = None
        self.callbacks: list[Callable[[Future], Any]] = []
        self.state: State = State.RUNNING

    def __iter__(self):
        if self.state != State.DONE:
            yield self
        return self.result

    def add_done_callback(self, callback):
        self.callbacks.append(callback)

    def set_result(self, result):
        self.state = State.DONE
        self.result = result
        for callback in self.callbacks:
            callback(self)


class FutureWithTime:
    def __init__(self, future: Future, time: float):
        self.wake_up_time: datetime = datetime.now() + timedelta(seconds=time)
        self.future = future

    def __lt__(self, other: "FutureWithTime"):
        return self.wake_up_time < other.wake_up_time
