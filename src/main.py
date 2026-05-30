from typing import Any, Generator

from src.adapters.api import ApiTaskSource
from src.adapters.file import FileTaskSource
from src.adapters.generator import GeneratorTaskSource
from src.controller.cli.base import CLIBase
from src.controller.cli.cli import CLI
from src.runtime.future import Future
from src.runtime.scheduler import entrypoint, scheduler
from src.service.interfaces import TaskSource
from src.service.task_service import TaskService


@entrypoint
def main() -> Generator[Future, Any, None]:
    """Wire up the task sources, run the CLI and stop the scheduler when done."""
    task_service = TaskService()

    api_task_source_todos: TaskSource = ApiTaskSource(
        "https://jsonplaceholder.typicode.com/todos"
    )
    task_service.add_task_source(api_task_source_todos)

    api_task_source_posts: TaskSource = ApiTaskSource(
        "https://jsonplaceholder.typicode.com/posts"
    )
    task_service.add_task_source(api_task_source_posts)

    api_task_source_comments: TaskSource = ApiTaskSource(
        "https://jsonplaceholder.typicode.com/comments"
    )
    task_service.add_task_source(api_task_source_comments)

    file_task_source: TaskSource = FileTaskSource("data/file.json")
    task_service.add_task_source(file_task_source)

    file_task_source2: TaskSource = FileTaskSource("data/file2.json")
    task_service.add_task_source(file_task_source2)

    generator_task_source: TaskSource = GeneratorTaskSource(500)
    task_service.add_task_source(generator_task_source)

    cli: CLIBase = CLI(task_service)

    yield from cli.run()
    scheduler.stop()


if __name__ == "__main__":
    main()
