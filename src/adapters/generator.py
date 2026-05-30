from typing import Iterator
import uuid

from src.models.task import Task


class GeneratorTaskSource:
    """Task source that generates tasks programmatically"""

    def __init__(self, task_count: int):
        """Store how many synthetic tasks this source should generate."""
        self.task_count = task_count

    def get_tasks(self) -> Iterator[Task]:
        """Yield ``task_count`` synthetic tasks with cycling priorities (1–5)"""
        for i in range(self.task_count):
            yield Task(
                task_id=uuid.uuid4(),
                description=f"Generated task {i + 1}",
                priority=(i % 5) + 1,
                payload={"i": i},
            )
