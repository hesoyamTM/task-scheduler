from typing import Iterator
from src.models.task import Task
import uuid


class GeneratorTaskSource:
    """Task source that generates tasks"""

    def __init__(self, task_count: int):
        self.task_count = task_count

    def get_tasks(self) -> Iterator[Task]:
        """Get tasks from genetator"""

        def generate_task():
            return Task(uuid.uuid4(), {"payload": "payload"})

        for _ in range(self.task_count):
            yield generate_task()
