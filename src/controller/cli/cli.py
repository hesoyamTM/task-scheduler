from src.models.task import Task
from loguru import logger


class CLI:
    """CLI"""

    def __init__(self, task_service):
        self.task_service = task_service

    def run(self):
        """Run"""
        print("Running CLI")

        try:
            tasks: list[Task] = self.task_service.get_tasks()

            for task in tasks:
                print(task)
        except Exception as e:
            logger.error(e)
