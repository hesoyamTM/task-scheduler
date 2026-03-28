from typing import Iterator
import json
import uuid

from loguru import logger

from src.models.task import Task


class FileTaskSource:
    """Task source that reads tasks from a JSON file"""

    def __init__(self, file_path: str):
        self.file_path = file_path

    def get_tasks(self) -> Iterator[Task]:
        """Yield tasks parsed from the JSON file"""
        try:
            with open(self.file_path) as f:
                json_data = json.load(f)
                tasks: list[Task] = []
                for item in json_data:
                    tasks.append(
                        Task(
                            task_id=uuid.uuid4(),
                            description=item.get("description", "No description"),
                            priority=item.get("priority", 3),
                        )
                    )
                return iter(tasks)
        except FileNotFoundError:
            logger.error(f"File {self.file_path} not found")
            return iter([])
        except json.JSONDecodeError:
            logger.error(f"Error decoding JSON from {self.file_path}")
            return iter([])
