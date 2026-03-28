import uuid
from unittest.mock import patch, MagicMock

import requests

from src.adapters.api import ApiTaskSource
from src.models.task import Task


class TestApiTaskSourceInit:
    def test_stores_api_url(self):
        source = ApiTaskSource("https://example.com/tasks")

        assert source.api_url == "https://example.com/tasks"


class TestApiTaskSourceGetTasks:
    def _mock_response(self, json_data, status_code=200):
        mock_resp = MagicMock()
        mock_resp.status_code = status_code
        mock_resp.json.return_value = json_data
        mock_resp.raise_for_status = MagicMock()
        return mock_resp

    def test_returns_tasks_from_list_response(self):
        mock_resp = self._mock_response([
            {"description": "task1", "priority": 1},
            {"description": "task2", "priority": 2},
        ])
        with patch("requests.get", return_value=mock_resp):
            source = ApiTaskSource("https://example.com/tasks")
            result = list(source.get_tasks())

        assert len(result) == 2

    def test_each_result_is_task_instance(self):
        mock_resp = self._mock_response([{"description": "task1", "priority": 1}])
        with patch("requests.get", return_value=mock_resp):
            source = ApiTaskSource("https://example.com/tasks")
            result = list(source.get_tasks())

        assert isinstance(result[0], Task)

    def test_task_description_matches_api_entry(self):
        mock_resp = self._mock_response([{"description": "fix bug", "priority": 1}])
        with patch("requests.get", return_value=mock_resp):
            source = ApiTaskSource("https://example.com/tasks")
            result = list(source.get_tasks())

        assert result[0].description == "fix bug"
        assert result[0].priority == 1

    def test_each_task_gets_unique_uuid(self):
        mock_resp = self._mock_response([
            {"description": "t1", "priority": 1},
            {"description": "t2", "priority": 2},
            {"description": "t3", "priority": 3},
        ])
        with patch("requests.get", return_value=mock_resp):
            source = ApiTaskSource("https://example.com/tasks")
            result = list(source.get_tasks())

        ids = [t.id for t in result]
        assert len(set(ids)) == 3

    def test_each_task_id_is_uuid(self):
        mock_resp = self._mock_response([{"description": "test", "priority": 1}])
        with patch("requests.get", return_value=mock_resp):
            source = ApiTaskSource("https://example.com/tasks")
            result = list(source.get_tasks())

        assert isinstance(result[0].id, uuid.UUID)

    def test_returns_empty_on_connection_error(self):
        with patch("requests.get", side_effect=requests.exceptions.ConnectionError):
            source = ApiTaskSource("https://example.com/tasks")
            result = list(source.get_tasks())

        assert result == []

    def test_returns_empty_on_timeout(self):
        with patch("requests.get", side_effect=requests.exceptions.Timeout):
            source = ApiTaskSource("https://example.com/tasks")
            result = list(source.get_tasks())

        assert result == []

    def test_returns_empty_on_http_error(self):
        mock_resp = MagicMock()
        mock_resp.raise_for_status.side_effect = requests.exceptions.HTTPError("500")
        with patch("requests.get", return_value=mock_resp):
            source = ApiTaskSource("https://example.com/tasks")
            result = list(source.get_tasks())

        assert result == []

    def test_returns_empty_on_invalid_json(self):
        mock_resp = MagicMock()
        mock_resp.raise_for_status = MagicMock()
        mock_resp.json.side_effect = ValueError("No JSON")
        with patch("requests.get", return_value=mock_resp):
            source = ApiTaskSource("https://example.com/tasks")
            result = list(source.get_tasks())

        assert result == []

    def test_returns_empty_when_response_is_not_list(self):
        mock_resp = self._mock_response({"key": "value"})
        with patch("requests.get", return_value=mock_resp):
            source = ApiTaskSource("https://example.com/tasks")
            result = list(source.get_tasks())

        assert result == []

    def test_calls_api_with_correct_url(self):
        mock_resp = self._mock_response([])
        with patch("requests.get", return_value=mock_resp) as mock_get:
            source = ApiTaskSource("https://example.com/tasks")
            list(source.get_tasks())

        mock_get.assert_called_once_with("https://example.com/tasks", timeout=10)

    def test_returns_iterator(self):
        mock_resp = self._mock_response([{"description": "test", "priority": 1}])
        with patch("requests.get", return_value=mock_resp):
            source = ApiTaskSource("https://example.com/tasks")
            result = source.get_tasks()

        assert hasattr(result, "__iter__")
