from src.service.task_service import TaskService
from src.adapters.api import ApiTaskSource
from src.adapters.file import FileTaskSource
from src.adapters.generator import GeneratorTaskSource
from src.service.interfaces import TaskSource
from src.controller.cli.cli import CLI
from src.controller.cli.base import CLIBase
import asyncio


def main():
    task_service = TaskService()

    api_task_source: TaskSource = ApiTaskSource(
        "https://jsonplaceholder.typicode.com/todos"
    )
    task_service.add_task_source(api_task_source)

    file_task_source: TaskSource = FileTaskSource("data/file.json")
    task_service.add_task_source(file_task_source)

    generator_task_source: TaskSource = GeneratorTaskSource(10)
    task_service.add_task_source(generator_task_source)

    cli: CLIBase = CLI(task_service)

    cli.run()


if __name__ == "__main__":
    main()
