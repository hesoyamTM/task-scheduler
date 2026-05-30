from typing import Generator, Any, Optional
from future import Future


class Task(Future):
    def __init__(self, coro: Generator[Future, Any, Any]):
        self.coro: Generator[Future, Any, Any] = coro
        self.result: Any = None
        self.cur_future: Optional[Future] = None
        super().__init__()

    def continue_task(self):
        try:
            result: Future = self.coro.send(None)
        except StopIteration as e:
            self.result = e.value
            self.set_result(None)
            return

        result.add_done_callback(self.wake_up)
        self.cur_future = result

    def wake_up(self, future):
        self.continue_task()
