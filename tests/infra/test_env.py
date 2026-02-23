"""Tests for infra/env.py."""

import os

import pytest

from openclaw.infra.env import Settings, get_settings, settings


def test_settings_defaults():
    """Test Settings has default values."""
    s = Settings()
    assert s.debug is False
    assert s.log_level == "INFO"
    assert s.log_format == "console"


def test_settings_from_env_debug(monkeypatch):
    """Test Settings loads debug from environment."""
    monkeypatch.setenv("OPENCLAW_DEBUG", "true")
    s = Settings()
    assert s.debug is True


def test_settings_from_env_log_level(monkeypatch):
    """Test Settings loads log_level from environment."""
    monkeypatch.setenv("OPENCLAW_LOG_LEVEL", "DEBUG")
    s = Settings()
    assert s.log_level == "DEBUG"


def test_settings_from_env_log_format(monkeypatch):
    """Test Settings loads log_format from environment."""
    monkeypatch.setenv("OPENCLAW_LOG_FORMAT", "json")
    s = Settings()
    assert s.log_format == "json"


def test_get_settings_cached():
    """Test get_settings returns cached instance."""
    s1 = get_settings()
    s2 = get_settings()
    assert s1 is s2


def test_settings_global_instance():
    """Test global settings instance exists."""
    assert settings is not None
    assert isinstance(settings, Settings)


def test_settings_extra_ignore(monkeypatch):
    """Test Settings ignores extra env variables."""
    monkeypatch.setenv("OPENCLAW_UNKNOWN_VAR", "value")
    # Should not raise
    s = Settings()
    assert s is not None
