from typing import Iterator
import json
import uuid

from loguru import logger

from src.models.task import Task


class FileTaskSource:
    """Task source that reads tasks from a JSON file"""

    def __init__(self, file_path: str):
        """Store the ``file_path`` of the JSON file to read tasks from."""
        self.file_path = file_path

    def get_tasks(self) -> Iterator[Task]:
        """Yield tasks parsed from the JSON file"""
        try:
            with open(self.file_path) as f:
                json_data = json.load(f)
                for item in json_data:
                    yield Task(
                        task_id=uuid.uuid4(),
                        description=item.get("description", "No description"),
                        priority=item.get("priority", 3),
                        payload=item.get("payload", {}),
                    )
        except FileNotFoundError:
            logger.error(f"File {self.file_path} not found")
        except json.JSONDecodeError:
            logger.error(f"Error decoding JSON from {self.file_path}")
