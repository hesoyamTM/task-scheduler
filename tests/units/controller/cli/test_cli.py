import uuid

from src.controller.cli.cli import CLI
from src.models.task import Task
from src.runtime.channel import Channel
from src.runtime.scheduler import scheduler


def make_task(**kwargs):
    defaults = {
        "task_id": uuid.uuid4(),
        "description": "Test task",
        "priority": 3,
    }
    defaults.update(kwargs)
    return Task(**defaults)


class FakeTaskService:
    """A task service backed by a pre-filled, already-closed channel."""

    def __init__(self, tasks):
        self.channel = Channel()
        for task in tasks:
            self.channel.send(task)
        self.channel.close()
        self.calls = 0

    def get_task_channel(self) -> Channel:
        self.calls += 1
        return self.channel


def run_cli(cli: CLI) -> None:
    scheduler.run_coroutine(cli.run())
    scheduler.run()


class TestCLIInit:
    def test_stores_task_service(self):
        service = FakeTaskService([])
        cli = CLI(service)

        assert cli.task_service is service


class TestCLIRun:
    def test_run_requests_the_task_channel(self):
        service = FakeTaskService([])
        cli = CLI(service)

        run_cli(cli)

        assert service.calls == 1

    def test_run_prints_each_task(self, capsys):
        task1 = make_task(description="task one")
        task2 = make_task(description="task two")
        cli = CLI(FakeTaskService([task1, task2]))

        run_cli(cli)

        out = capsys.readouterr().out
        assert "task one" in out
        assert "task two" in out

    def test_run_reports_when_channel_closes(self, capsys):
        cli = CLI(FakeTaskService([]))

        run_cli(cli)

        out = capsys.readouterr().out
        assert "Channel closed" in out
