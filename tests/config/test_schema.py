"""Tests for config/schema.py."""

import pytest
from pydantic import ValidationError

from openclaw.config.schema import (
    AgentsConfig,
    ChannelsConfig,
    Config,
    GatewayConfig,
    LoggingConfig,
)


class TestGatewayConfig:
    def test_defaults(self):
        cfg = GatewayConfig()
        assert cfg.host == "localhost"
        assert cfg.port == 8765
        assert cfg.websocket_path == "/ws"

    def test_custom_values(self):
        cfg = GatewayConfig(host="0.0.0.0", port=9000, websocket_path="/socket")
        assert cfg.host == "0.0.0.0"
        assert cfg.port == 9000
        assert cfg.websocket_path == "/socket"

    def test_invalid_port_low(self):
        with pytest.raises(ValidationError):
            GatewayConfig(port=0)

    def test_invalid_port_high(self):
        with pytest.raises(ValidationError):
            GatewayConfig(port=70000)


class TestAgentsConfig:
    def test_defaults(self):
        cfg = AgentsConfig()
        assert cfg.default_model == "claude-3-sonnet-20240229"
        assert cfg.max_tokens == 4096
        assert cfg.temperature == 0.7

    def test_custom_values(self):
        cfg = AgentsConfig(default_model="gpt-4", max_tokens=2000, temperature=0.5)
        assert cfg.default_model == "gpt-4"
        assert cfg.max_tokens == 2000
        assert cfg.temperature == 0.5

    def test_invalid_temperature_low(self):
        with pytest.raises(ValidationError):
            AgentsConfig(temperature=-0.1)

    def test_invalid_temperature_high(self):
        with pytest.raises(ValidationError):
            AgentsConfig(temperature=2.5)


class TestChannelsConfig:
    def test_defaults(self):
        cfg = ChannelsConfig()
        assert cfg.enabled == []
        assert cfg.telegram_token is None
        assert cfg.discord_token is None
        assert cfg.slack_token is None

    def test_custom_values(self):
        cfg = ChannelsConfig(enabled=["telegram", "discord"], telegram_token="test_token")
        assert cfg.enabled == ["telegram", "discord"]
        assert cfg.telegram_token == "test_token"


class TestLoggingConfig:
    def test_defaults(self):
        cfg = LoggingConfig()
        assert cfg.level == "INFO"
        assert cfg.format == "console"
        assert cfg.file is None

    def test_custom_values(self):
        cfg = LoggingConfig(level="DEBUG", format="json", file="/var/log/openclaw.log")
        assert cfg.level == "DEBUG"
        assert cfg.format == "json"

    def test_level_case_insensitive(self):
        cfg = LoggingConfig(level="debug")
        assert cfg.level == "DEBUG"

    def test_invalid_level(self):
        with pytest.raises(ValidationError):
            LoggingConfig(level="INVALID")

    def test_invalid_format(self):
        with pytest.raises(ValidationError):
            LoggingConfig(format="xml")


class TestConfig:
    def test_defaults(self):
        cfg = Config()
        assert isinstance(cfg.gateway, GatewayConfig)
        assert isinstance(cfg.agents, AgentsConfig)
        assert isinstance(cfg.channels, ChannelsConfig)
        assert isinstance(cfg.logging, LoggingConfig)

    def test_nested_config(self):
        cfg = Config(gateway={"host": "0.0.0.0", "port": 9000})
        assert cfg.gateway.host == "0.0.0.0"
        assert cfg.gateway.port == 9000

    def test_extra_fields_forbidden(self):
        with pytest.raises(ValidationError):
            Config(unknown_field="value")
