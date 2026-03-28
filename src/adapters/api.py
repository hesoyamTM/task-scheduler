from typing import Iterator
import uuid

import requests
from loguru import logger

from src.models.task import Task


class ApiTaskSource:
    """Task source that fetches tasks from a remote HTTP API"""

    def __init__(self, api_url: str):
        self.api_url = api_url

    def get_tasks(self) -> Iterator[Task]:
        """Fetch tasks from the API and return them as an iterator"""
        try:
            response = requests.get(self.api_url, timeout=10)
            response.raise_for_status()

            tasks: list[Task] = []
            data = response.json()

            if isinstance(data, list):
                for item in data:
                    tasks.append(
                        Task(
                            task_id=uuid.uuid4(),
                            description=item.get("description", "API task"),
                            priority=item.get("priority", 3),
                        )
                    )
            else:
                logger.error(f"Unexpected data format: {type(data)}")

            return iter(tasks)

        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching tasks: {e}")
            return iter([])
        except ValueError as e:
            logger.error(f"Error decoding JSON: {e}")
            return iter([])
