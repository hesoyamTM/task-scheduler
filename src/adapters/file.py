from src.models.task import Task
from typing import Iterator
import json
import uuid
from loguru import logger


class FileTaskSource:
    """Task source that reads tasks from a file"""

    def __init__(self, file_path: str):
        self.file_path = file_path

    def get_tasks(self) -> Iterator[Task]:
        """Get tasks from file"""
        tasks: list[Task] = []

        try:
            with open(self.file_path) as f:
                json_data = json.load(f)
                for task in json_data:
                    tasks.append(Task(uuid.uuid4(), task))
        except FileNotFoundError:
            logger.error(f"File {self.file_path} not found")
            return iter([])
        except json.JSONDecodeError:
            logger.error(f"Error decoding JSON from {self.file_path}")
            return iter([])

        return iter(tasks)
