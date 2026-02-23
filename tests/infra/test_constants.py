"""Tests for infra/constants.py."""

from openclaw.infra.constants import DEFAULT_CONFIG_PATH, DEFAULT_HOST, DEFAULT_PORT, VERSION


def test_version_exists():
    """Test that VERSION constant exists and is a string."""
    assert isinstance(VERSION, str)
    assert len(VERSION) > 0


def test_default_host():
    """Test that DEFAULT_HOST is localhost."""
    assert DEFAULT_HOST == "localhost"


def test_default_port():
    """Test that DEFAULT_PORT is 8765."""
    assert DEFAULT_PORT == 8765


def test_default_config_path():
    """Test that DEFAULT_CONFIG_PATH is set."""
    assert DEFAULT_CONFIG_PATH == "~/.openclaw/config.yaml"
