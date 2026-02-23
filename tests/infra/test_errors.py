"""Tests for infra/errors.py."""

import pytest

from openclaw.infra.errors import (
    ChannelError,
    ConfigError,
    GatewayError,
    OpenClawError,
    RuntimeError,
)


def test_openclaw_error_base():
    """Test base OpenClawError can be raised and caught."""
    with pytest.raises(OpenClawError):
        raise OpenClawError("Test error")


def test_openclaw_error_default_message():
    """Test OpenClawError has default message."""
    err = OpenClawError()
    assert err.message == "An OpenClaw error occurred"


def test_openclaw_error_custom_message():
    """Test OpenClawError with custom message."""
    err = OpenClawError("Custom error")
    assert err.message == "Custom error"


def test_config_error():
    """Test ConfigError inherits from OpenClawError."""
    with pytest.raises(OpenClawError):
        raise ConfigError("Config failed")
    
    with pytest.raises(ConfigError):
        raise ConfigError("Config failed")


def test_config_error_default_message():
    """Test ConfigError has default message."""
    err = ConfigError()
    assert err.message == "Configuration error"


def test_runtime_error():
    """Test RuntimeError inherits from OpenClawError."""
    with pytest.raises(OpenClawError):
        raise RuntimeError("Runtime failed")
    
    with pytest.raises(RuntimeError):
        raise RuntimeError("Runtime failed")


def test_runtime_error_default_message():
    """Test RuntimeError has default message."""
    err = RuntimeError()
    assert err.message == "Runtime error"


def test_channel_error():
    """Test ChannelError inherits from OpenClawError."""
    with pytest.raises(OpenClawError):
        raise ChannelError("Channel failed")
    
    with pytest.raises(ChannelError):
        raise ChannelError("Channel failed")


def test_channel_error_default_message():
    """Test ChannelError has default message."""
    err = ChannelError()
    assert err.message == "Channel error"


def test_gateway_error():
    """Test GatewayError inherits from OpenClawError."""
    with pytest.raises(OpenClawError):
        raise GatewayError("Gateway failed")
    
    with pytest.raises(GatewayError):
        raise GatewayError("Gateway failed")


def test_gateway_error_default_message():
    """Test GatewayError has default message."""
    err = GatewayError()
    assert err.message == "Gateway error"
