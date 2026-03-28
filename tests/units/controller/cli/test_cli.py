import uuid
import pytest
from unittest.mock import MagicMock, patch
from src.controller.cli.cli import CLI
from src.models.task import Task


def make_task(**kwargs):
    defaults = {
        "task_id": uuid.uuid4(),
        "description": "Test task",
        "priority": 3,
    }
    defaults.update(kwargs)
    return Task(**defaults)


class TestCLIInit:
    def test_stores_task_service(self):
        mock_service = MagicMock()
        cli = CLI(mock_service)

        assert cli.task_service is mock_service


class TestCLIRun:
    def test_run_calls_get_tasks(self, capsys):
        mock_service = MagicMock()
        mock_service.get_tasks.return_value = []
        cli = CLI(mock_service)

        cli.run()

        mock_service.get_tasks.assert_called_once()

    def test_run_prints_each_task(self, capsys):
        task1 = make_task(description="task one")
        task2 = make_task(description="task two")
        mock_service = MagicMock()
        mock_service.get_tasks.return_value = [task1, task2]
        cli = CLI(mock_service)

        cli.run()

        captured = capsys.readouterr()
        assert str(task1) in captured.out
        assert str(task2) in captured.out

    def test_run_with_empty_task_list(self, capsys):
        mock_service = MagicMock()
        mock_service.get_tasks.return_value = []
        cli = CLI(mock_service)

        cli.run()

        captured = capsys.readouterr()
        assert captured.out.strip() == "Running CLI"

    def test_run_handles_service_exception_gracefully(self, capsys):
        mock_service = MagicMock()
        mock_service.get_tasks.side_effect = RuntimeError("Service failure")
        cli = CLI(mock_service)

        cli.run()

    def test_run_prints_single_task(self, capsys):
        task = make_task()
        mock_service = MagicMock()
        mock_service.get_tasks.return_value = [task]
        cli = CLI(mock_service)

        cli.run()

        captured = capsys.readouterr()
        assert str(task) in captured.out
