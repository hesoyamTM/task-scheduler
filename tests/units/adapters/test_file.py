import json
import uuid

import pytest

from src.adapters.file import FileTaskSource
from src.models.task import Task


class TestFileTaskSourceInit:
    def test_stores_file_path(self):
        source = FileTaskSource("/some/path/tasks.json")

        assert source.file_path == "/some/path/tasks.json"


class TestFileTaskSourceGetTasks:
    def test_returns_tasks_from_valid_json_list(self, tmp_path):
        data = [
            {"description": "task1", "priority": 1},
            {"description": "task2", "priority": 2},
        ]
        file = tmp_path / "tasks.json"
        file.write_text(json.dumps(data))

        source = FileTaskSource(str(file))
        result = list(source.get_tasks())

        assert len(result) == 2

    def test_each_result_is_task_instance(self, tmp_path):
        data = [{"description": "task1", "priority": 1}]
        file = tmp_path / "tasks.json"
        file.write_text(json.dumps(data))

        source = FileTaskSource(str(file))
        result = list(source.get_tasks())

        assert isinstance(result[0], Task)

    def test_task_description_matches_json_entry(self, tmp_path):
        data = [{"description": "do laundry", "priority": 2}]
        file = tmp_path / "tasks.json"
        file.write_text(json.dumps(data))

        source = FileTaskSource(str(file))
        result = list(source.get_tasks())

        assert result[0].description == "do laundry"
        assert result[0].priority == 2

    def test_each_task_gets_unique_uuid(self, tmp_path):
        data = [
            {"description": "t1", "priority": 1},
            {"description": "t2", "priority": 2},
            {"description": "t3", "priority": 3},
        ]
        file = tmp_path / "tasks.json"
        file.write_text(json.dumps(data))

        source = FileTaskSource(str(file))
        result = list(source.get_tasks())
        ids = [t.id for t in result]

        assert len(set(ids)) == 3

    def test_each_task_id_is_uuid(self, tmp_path):
        data = [{"description": "test", "priority": 1}]
        file = tmp_path / "tasks.json"
        file.write_text(json.dumps(data))

        source = FileTaskSource(str(file))
        result = list(source.get_tasks())

        assert isinstance(result[0].id, uuid.UUID)

    def test_returns_empty_list_when_file_not_found(self):
        source = FileTaskSource("/nonexistent/path/tasks.json")

        result = list(source.get_tasks())

        assert result == []

    def test_returns_empty_list_on_invalid_json(self, tmp_path):
        file = tmp_path / "bad.json"
        file.write_text("not valid json {{{")

        source = FileTaskSource(str(file))
        result = list(source.get_tasks())

        assert result == []

    def test_returns_empty_list_for_empty_json_array(self, tmp_path):
        file = tmp_path / "empty.json"
        file.write_text("[]")

        source = FileTaskSource(str(file))
        result = list(source.get_tasks())

        assert result == []

    def test_returns_iterator(self, tmp_path):
        data = [{"description": "test", "priority": 1}]
        file = tmp_path / "tasks.json"
        file.write_text(json.dumps(data))

        source = FileTaskSource(str(file))
        result = source.get_tasks()

        assert hasattr(result, "__iter__")
        assert hasattr(result, "__next__")
