"""Shared pytest fixtures for OpenClaw tests."""

import os
import tempfile
from pathlib import Path
from typing import Any

import pytest


@pytest.fixture
def tmp_config_dir(tmp_path: Path) -> Path:
    config_dir = tmp_path / ".openclaw"
    config_dir.mkdir()
    return config_dir


@pytest.fixture
def sample_config_yaml() -> str:
    return """
gateway:
  host: localhost
  port: 8765
agents:
  default_model: claude-3-sonnet-20240229
  max_tokens: 4096
logging:
  level: INFO
  format: console
"""


@pytest.fixture
def sample_env_vars(monkeypatch: pytest.MonkeyPatch) -> dict[str, str]:
    env_vars = {
        "OPENCLAW_DEBUG": "true",
        "OPENCLAW_LOG_LEVEL": "DEBUG",
        "OPENCLAW_LOG_FORMAT": "json",
    }
    for key, value in env_vars.items():
        monkeypatch.setenv(key, value)
    return env_vars


@pytest.fixture
def mock_settings(monkeypatch: pytest.MonkeyPatch) -> Any:
    from openclaw.infra.env import Settings, get_settings

    get_settings.cache_clear()
    test_settings = Settings(debug=True, log_level="DEBUG", log_format="json")
    monkeypatch.setattr("openclaw.infra.env.settings", test_settings)
    return test_settings
