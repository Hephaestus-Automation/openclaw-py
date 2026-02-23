"""Tests for logging module."""
import logging

import pytest

from openclaw.logging import configure_logging, get_logger


class TestGetLogger:
    def test_get_logger_returns_logger(self):
        logger = get_logger("test")
        assert logger is not None
    def test_get_logger_with_name(self):
        logger = get_logger("test.module")
        assert logger is not None
    def test_get_logger_without_name(self):
        logger = get_logger()
        assert logger is not None


class TestConfigureLogging:
    def test_configure_logging_does_not_raise(self, monkeypatch):
        from openclaw.infra.env import get_settings
        get_settings.cache_clear()
        monkeypatch.setenv("OPENCLAW_LOG_LEVEL", "DEBUG")
        monkeypatch.setenv("OPENCLAW_LOG_FORMAT", "console")
        from openclaw.infra import env
        monkeypatch.setattr("openclaw.logging.settings", env.get_settings())
        configure_logging()

    def test_configure_logging_json_does_not_raise(self, monkeypatch):
        from openclaw.infra.env import get_settings
        get_settings.cache_clear()
        monkeypatch.setenv("OPENCLAW_LOG_LEVEL", "INFO")
        monkeypatch.setenv("OPENCLAW_LOG_FORMAT", "json")
        from openclaw.infra import env
        monkeypatch.setattr("openclaw.logging.settings", env.get_settings())
        configure_logging()

    def test_configure_logging_warning_does_not_raise(self, monkeypatch):
        from openclaw.infra.env import get_settings
        get_settings.cache_clear()
        monkeypatch.setenv("OPENCLAW_LOG_LEVEL", "WARNING")
        from openclaw.infra import env
        monkeypatch.setattr("openclaw.logging.settings", env.get_settings())
        configure_logging()
