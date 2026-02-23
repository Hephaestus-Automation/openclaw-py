"""Tests for channel abstractions."""

import pytest
from datetime import datetime
from typing import AsyncIterator

from openclaw.channels import (
    Channel,
    ChannelRegistry,
    Message,
    MessageEvent,
    EditEvent,
    DeleteEvent,
    ReactionEvent,
)
from openclaw.types import ChannelType


class DummyChannel(Channel):
    """Dummy channel implementation for testing."""

    async def connect(self) -> None:
        pass

    async def disconnect(self) -> None:
        pass

    async def send(self, message: Message) -> None:
        pass

    async def receive(self) -> AsyncIterator[Message]:
        if False:
            yield  # pragma: no cover

    def get_me(self) -> str:
        return "dummy"

    def get_chat(self) -> str:
        return "dummy-chat"


class TestChannelABC:
    """Test Channel abstract base class."""

    def test_abstract_channel_cannot_instantiate(self):
        """Test that Channel ABC cannot be instantiated."""
        with pytest.raises(TypeError):
            Channel()

    @pytest.mark.asyncio
    async def test_dummy_channel_lifecycle(self):
        """Test dummy channel connect/disconnect."""
        dc = DummyChannel()
        await dc.connect()
        await dc.disconnect()

    @pytest.mark.asyncio
    async def test_dummy_channel_send(self):
        """Test dummy channel send."""
        dc = DummyChannel()
        msg = Message(
            id="1",
            text="hello",
            channel=ChannelType.TELEGRAM,
            sender="user",
        )
        await dc.send(msg)

    @pytest.mark.asyncio
    async def test_dummy_channel_receive(self):
        """Test dummy channel receive."""
        dc = DummyChannel()
        messages = []
        async for msg in dc.receive():
            messages.append(msg)
        assert messages == []

    def test_dummy_channel_get_me(self):
        """Test dummy channel get_me."""
        dc = DummyChannel()
        assert dc.get_me() == "dummy"

    def test_dummy_channel_get_chat(self):
        """Test dummy channel get_chat."""
        dc = DummyChannel()
        assert dc.get_chat() == "dummy-chat"


class TestMessage:
    """Test Message model."""

    def test_message_creation(self):
        """Test creating a message."""
        m = Message(
            id="m1",
            text="hello",
            channel=ChannelType.TELEGRAM,
            sender="alice",
        )
        assert m.id == "m1"
        assert m.text == "hello"
        assert m.channel == ChannelType.TELEGRAM
        assert m.sender == "alice"
        assert isinstance(m.timestamp, datetime)
        assert m.metadata == {}

    def test_message_with_metadata(self):
        """Test message with metadata."""
        m = Message(
            id="m2",
            text="hi",
            channel=ChannelType.DISCORD,
            sender="bob",
            metadata={"reply_to": "m1"},
        )
        assert m.metadata == {"reply_to": "m1"}


class TestEvents:
    """Test event types."""

    def test_message_event(self):
        """Test MessageEvent."""
        msg = Message(
            id="m1",
            text="hello",
            channel=ChannelType.TELEGRAM,
            sender="alice",
        )
        me = MessageEvent(message=msg)
        assert me.type == "message"
        assert me.message.id == "m1"

    def test_edit_event(self):
        """Test EditEvent."""
        ed = EditEvent(message_id="m1", new_text="hello again")
        assert ed.type == "edit"
        assert ed.message_id == "m1"
        assert ed.new_text == "hello again"

    def test_delete_event(self):
        """Test DeleteEvent."""
        de = DeleteEvent(message_id="m1")
        assert de.type == "delete"
        assert de.message_id == "m1"

    def test_reaction_event(self):
        """Test ReactionEvent."""
        re = ReactionEvent(message_id="m1", reaction="👍")
        assert re.type == "reaction"
        assert re.message_id == "m1"
        assert re.reaction == "👍"


class TestChannelRegistry:
    """Test ChannelRegistry."""

    def test_register_and_create(self):
        """Test registering and creating channels."""
        registry = ChannelRegistry()
        registry.register(ChannelType.TELEGRAM, DummyChannel)
        ch = registry.create(ChannelType.TELEGRAM)
        assert isinstance(ch, DummyChannel)

    def test_unregister(self):
        """Test unregistering channels."""
        registry = ChannelRegistry()
        registry.register(ChannelType.TELEGRAM, DummyChannel)
        registry.unregister(ChannelType.TELEGRAM)
        with pytest.raises(KeyError):
            registry.create(ChannelType.TELEGRAM)

    def test_create_unregistered_raises(self):
        """Test creating unregistered channel raises."""
        registry = ChannelRegistry()
        with pytest.raises(KeyError):
            registry.create(ChannelType.DISCORD)

    def test_list_registered(self):
        """Test listing registered channels."""
        registry = ChannelRegistry()
        registry.register(ChannelType.TELEGRAM, DummyChannel)
        registry.register(ChannelType.DISCORD, DummyChannel)
        types = registry.list_registered()
        assert ChannelType.TELEGRAM in types
        assert ChannelType.DISCORD in types

    def test_is_registered(self):
        """Test checking if channel is registered."""
        registry = ChannelRegistry()
        assert not registry.is_registered(ChannelType.TELEGRAM)
        registry.register(ChannelType.TELEGRAM, DummyChannel)
        assert registry.is_registered(ChannelType.TELEGRAM)
