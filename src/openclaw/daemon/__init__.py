"""Daemon mode for running OpenClaw as a background service."""

from __future__ import annotations

import atexit
import os
import signal
import sys
from pathlib import Path
from typing import Any

from openclaw.infra.errors import RuntimeError


class DaemonError(RuntimeError):
    """Daemon-related error."""

    def __init__(self, message: str = "Daemon error") -> None:
        super().__init__(message)


class DaemonManager:
    """Manager for running OpenClaw as a daemon."""

    def __init__(self, pid_file: str | None = None) -> None:
        self.pid_file = Path(pid_file) if pid_file else Path.home() / ".openclaw" / "openclaw.pid"
        self._daemonized = False

    def start(self, target: Any, *args: Any, **kwargs: Any) -> None:
        """Start the daemon process."""
        if self.is_running():
            raise DaemonError("Daemon is already running")

        self._daemonize()
        self._write_pid()

        # Register cleanup on exit
        atexit.register(self._remove_pid)

        # Handle signals
        signal.signal(signal.SIGTERM, self._signal_handler)
        signal.signal(signal.SIGINT, self._signal_handler)

        # Run the target function
        try:
            target(*args, **kwargs)
        except Exception as e:
            self._remove_pid()
            raise DaemonError(f"Daemon target failed: {e}")

    def stop(self) -> None:
        """Stop the daemon process."""
        if not self.is_running():
            raise DaemonError("Daemon is not running")

        pid = self._read_pid()
        if pid is None:
            raise DaemonError("Could not read PID file")

        try:
            os.kill(pid, signal.SIGTERM)
        except ProcessLookupError:
            # Process already dead, clean up PID file
            self._remove_pid()
        except OSError as e:
            raise DaemonError(f"Failed to stop daemon: {e}")

    def restart(self, target: Any, *args: Any, **kwargs: Any) -> None:
        """Restart the daemon."""
        try:
            self.stop()
        except DaemonError:
            pass  # Not running
        self.start(target, *args, **kwargs)

    def status(self) -> dict[str, Any]:
        """Get daemon status."""
        pid = self._read_pid()
        if pid is None:
            return {"running": False, "pid": None}

        try:
            os.kill(pid, 0)  # Check if process exists
            return {"running": True, "pid": pid}
        except ProcessLookupError:
            return {"running": False, "pid": pid, "stale": True}
        except OSError:
            return {"running": False, "pid": pid}

    def is_running(self) -> bool:
        """Check if daemon is running."""
        return self.status()["running"]

    def _daemonize(self) -> None:
        """Daemonize the process (Unix only)."""
        if sys.platform == "win32":
            return  # Windows doesn't support fork

        try:
            pid = os.fork()
            if pid > 0:
                sys.exit(0)  # Parent exits
        except OSError as e:
            raise DaemonError(f"Fork failed: {e}")

        os.chdir("/")
        os.setsid()
        os.umask(0)

        try:
            pid = os.fork()
            if pid > 0:
                sys.exit(0)  # Parent exits
        except OSError as e:
            raise DaemonError(f"Second fork failed: {e}")

        # Redirect standard file descriptors
        sys.stdout.flush()
        sys.stderr.flush()

        with open(os.devnull, "r") as f:
            os.dup2(f.fileno(), sys.stdin.fileno())
        with open(os.devnull, "a+") as f:
            os.dup2(f.fileno(), sys.stdout.fileno())
            os.dup2(f.fileno(), sys.stderr.fileno())

        self._daemonized = True

    def _write_pid(self) -> None:
        """Write PID to file."""
        self.pid_file.parent.mkdir(parents=True, exist_ok=True)
        self.pid_file.write_text(str(os.getpid()))

    def _read_pid(self) -> int | None:
        """Read PID from file."""
        try:
            return int(self.pid_file.read_text().strip())
        except (FileNotFoundError, ValueError):
            return None

    def _remove_pid(self) -> None:
        """Remove PID file."""
        try:
            self.pid_file.unlink()
        except FileNotFoundError:
            pass

    def _signal_handler(self, signum: int, _frame: Any) -> None:
        """Handle signals."""
        self._remove_pid()
        sys.exit(0)
