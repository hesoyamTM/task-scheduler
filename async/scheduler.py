from task import Task
from future import Future, FutureWithTime
from datetime import datetime
from typing import Generator, Any
import heapq
import threading


class Scheduler:
    def __init__(self):
        self.queue: list[Task] = []
        self.sleeping: list[FutureWithTime] = []
        self.is_running: bool = False

    def add_task(self, task: Task):
        self.queue.append(task)

    def call_later(self, seconds: float, future: Future):
        future_with_time = FutureWithTime(future, seconds)
        heapq.heappush(self.sleeping, future_with_time)

    def _run_loop(self):
        self.is_running = True
        while True:
            if self.sleeping:
                sleeping = self.sleeping[0]
                if sleeping.wake_up_time < datetime.now():
                    sleeping.future.set_result(None)
                    heapq.heappop(self.sleeping)
            if self.queue:
                task = self.queue.pop(0)
                task.continue_task()

    def start(self):
        thread = threading.Thread(target=self._run_loop, daemon=True)
        thread.start()

    def run_task(self, coro: Generator[Future, Any, Any]) -> Task:
        task = Task(coro)
        self.add_task(task)
        return task


scheduler = Scheduler()


def sleep(seconds: float):
    future = Future()
    scheduler.call_later(seconds, future)
    yield from future
