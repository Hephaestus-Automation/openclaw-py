"""Tests for daemon module."""

import pytest
from unittest.mock import MagicMock, patch

from openclaw.daemon import DaemonError, DaemonManager


class TestDaemonManager:
    def test_init(self) -> None:
        manager = DaemonManager()
        assert manager.pid_file is not None

    def test_init_with_custom_pid_file(self) -> None:
        manager = DaemonManager("/tmp/test.pid")
        assert str(manager.pid_file) == "/tmp/test.pid"

    def test_status_no_pid_file(self) -> None:
        manager = DaemonManager("/nonexistent/path.pid")
        status = manager.status()
        assert status["running"] is False
        assert status["pid"] is None

    def test_is_running_no_pid_file(self) -> None:
        manager = DaemonManager("/nonexistent/path.pid")
        assert manager.is_running() is False

    @patch("os.kill")
    def test_status_running(self, mock_kill) -> None:
        manager = DaemonManager()
        with patch.object(manager, "_read_pid", return_value=1234):
            mock_kill.return_value = None  # Process exists
            status = manager.status()
            assert status["running"] is True
            assert status["pid"] == 1234

    @patch("os.kill")
    def test_status_stale_pid(self, mock_kill) -> None:
        manager = DaemonManager()
        with patch.object(manager, "_read_pid", return_value=1234):
            mock_kill.side_effect = ProcessLookupError()
            status = manager.status()
            assert status["running"] is False
            assert status["stale"] is True

    def test_read_pid(self) -> None:
        manager = DaemonManager()
        with patch("pathlib.Path.read_text", return_value="1234"):
            pid = manager._read_pid()
            assert pid == 1234

    def test_read_pid_no_file(self) -> None:
        manager = DaemonManager()
        with patch("pathlib.Path.read_text", side_effect=FileNotFoundError()):
            pid = manager._read_pid()
            assert pid is None

    def test_write_pid(self) -> None:
        manager = DaemonManager()
        with patch("pathlib.Path.mkdir") as mock_mkdir, \
             patch("pathlib.Path.write_text") as mock_write, \
             patch("os.getpid", return_value=1234):
            manager._write_pid()
            mock_mkdir.assert_called_once_with(parents=True, exist_ok=True)
            mock_write.assert_called_once_with("1234")

    def test_remove_pid(self) -> None:
        manager = DaemonManager()
        with patch("pathlib.Path.unlink") as mock_unlink:
            manager._remove_pid()
            mock_unlink.assert_called_once()

    def test_stop_not_running_raises(self) -> None:
        manager = DaemonManager("/nonexistent/path.pid")
        with pytest.raises(DaemonError, match="not running"):
            manager.stop()
