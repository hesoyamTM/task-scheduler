from typing import Iterator
from src.models.task import Task
import requests
import uuid
from loguru import logger


class ApiTaskSource:
    """Task source that reads tasks from an API"""

    def __init__(self, api_url: str):
        self.api_url = api_url

    def get_tasks(self) -> Iterator[Task]:
        """Get tasks from API"""
        try:
            response = requests.get(self.api_url, timeout=10)
            response.raise_for_status()

            tasks: list[Task] = []
            data = response.json()

            if isinstance(data, list):
                for task in data:
                    tasks.append(Task(uuid.uuid4(), task))
            else:
                logger.error(f"Unexpected data format: {type(data)}")

            return iter(tasks)

        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching tasks: {e}")
            return iter([])
        except ValueError as e:
            logger.error(f"Error decoding JSON: {e}")
            return iter([])
