"""Tests for types module."""

from datetime import datetime

import pytest

from openclaw.types import (
    ChannelType,
    Event,
    EventType,
    Message,
    MessageRole,
    Session,
    SessionState,
    Tool,
    ToolCall,
    ToolResult,
)


class TestMessageRole:
    def test_values(self):
        assert MessageRole.SYSTEM == "system"
        assert MessageRole.USER == "user"
        assert MessageRole.ASSISTANT == "assistant"
        assert MessageRole.TOOL == "tool"


class TestEventType:
    def test_values(self):
        assert EventType.MESSAGE == "message"
        assert EventType.TOOL_CALL == "tool_call"
        assert EventType.ERROR == "error"


class TestChannelType:
    def test_values(self):
        assert ChannelType.TELEGRAM == "telegram"
        assert ChannelType.DISCORD == "discord"
        assert ChannelType.SLACK == "slack"


class TestMessage:
    def test_create_message(self):
        msg = Message(role=MessageRole.USER, content="Hello")
        assert msg.role == MessageRole.USER
        assert msg.content == "Hello"
        assert isinstance(msg.timestamp, datetime)

    def test_message_with_metadata(self):
        msg = Message(role=MessageRole.USER, content="Hello", metadata={"key": "value"})
        assert msg.metadata == {"key": "value"}


class TestToolCall:
    def test_create_tool_call(self):
        call = ToolCall(id="call_123", name="test_tool", arguments={"arg": "value"})
        assert call.id == "call_123"
        assert call.name == "test_tool"
        assert call.arguments == {"arg": "value"}


class TestToolResult:
    def test_create_result(self):
        result = ToolResult(call_id="call_123", result="success")
        assert result.call_id == "call_123"
        assert result.result == "success"
        assert result.error is None

    def test_create_error_result(self):
        result = ToolResult(call_id="call_123", result=None, error="Failed")
        assert result.error == "Failed"


class TestEvent:
    def test_create_event(self):
        event = Event(type=EventType.MESSAGE, data={"text": "hello"})
        assert event.type == EventType.MESSAGE
        assert event.data == {"text": "hello"}


class TestSession:
    def test_create_session(self):
        session = Session(id="session_123")
        assert session.id == "session_123"
        assert session.state == SessionState.ACTIVE

    def test_session_with_channel(self):
        session = Session(id="session_123", channel=ChannelType.TELEGRAM)
        assert session.channel == ChannelType.TELEGRAM


class TestTool:
    def test_create_tool(self):
        tool = Tool(name="test", description="A test tool")
        assert tool.name == "test"
        assert tool.description == "A test tool"

    def test_tool_with_parameters(self):
        tool = Tool(
            name="test",
            description="A test tool",
            parameters={"type": "object"},
            required=["arg1"],
        )
        assert tool.required == ["arg1"]
