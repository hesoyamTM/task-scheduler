from src.service.interfaces import TaskSource
from src.models.task import Task
from loguru import logger


class TaskService:
    """Service for managing tasks"""

    def __init__(self):
        self.task_sources: list[TaskSource] = []

    def add_task_source(self, task_source: TaskSource):
        """Add a task source"""
        self.task_sources.append(task_source)

    def get_tasks(self) -> list[Task]:
        """Get tasks from all task sources"""
        tasks = []
        for task_source in self.task_sources:
            if not isinstance(task_source, TaskSource):
                logger.warning(
                    f"Task source {task_source} is not a TaskSource",
                    task_source=task_source,
                )
                continue

            tasks.extend(task_source.get_tasks())
        return tasks
