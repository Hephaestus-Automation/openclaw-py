"""Channel abstractions for OpenClaw."""

from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import datetime
from typing import Any, AsyncIterator

from pydantic import BaseModel, Field

from openclaw.types import ChannelType


class Message(BaseModel):
    """Unified message object across channels."""

    id: str
    text: str
    channel: ChannelType
    sender: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    metadata: dict[str, Any] = Field(default_factory=dict)


class Event(BaseModel):
    """Base event type for channel events."""

    type: str
    data: dict[str, Any] = Field(default_factory=dict)
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class MessageEvent(Event):
    """Event for incoming messages."""

    type: str = "message"
    message: Message


class EditEvent(Event):
    """Event for message edits."""

    type: str = "edit"
    message_id: str
    new_text: str


class DeleteEvent(Event):
    """Event for message deletions."""

    type: str = "delete"
    message_id: str


class ReactionEvent(Event):
    """Event for message reactions."""

    type: str = "reaction"
    message_id: str
    reaction: str


class Channel(ABC):
    """Abstract base class for chat channels."""

    @abstractmethod
    async def connect(self) -> None:
        """Establish a connection to the channel."""
        raise NotImplementedError

    @abstractmethod
    async def disconnect(self) -> None:
        """Terminate the connection to the channel."""
        raise NotImplementedError

    @abstractmethod
    async def send(self, message: Message) -> None:
        """Send a message through the channel."""
        raise NotImplementedError

    @abstractmethod
    async def receive(self) -> AsyncIterator[Message]:
        """Async iterator yielding incoming messages."""
        raise NotImplementedError

    @abstractmethod
    def get_me(self) -> str:
        """Return an identifier for the current bot/user on this channel."""
        raise NotImplementedError

    @abstractmethod
    def get_chat(self) -> str:
        """Return the chat context identifier for this channel."""
        raise NotImplementedError


class ChannelRegistry:
    """Registry for channel implementations."""

    def __init__(self) -> None:
        self._registry: dict[ChannelType, type[Channel]] = {}

    def register(self, channel_type: ChannelType, channel_cls: type[Channel]) -> None:
        """Register a channel class for a channel type."""
        self._registry[channel_type] = channel_cls

    def unregister(self, channel_type: ChannelType) -> None:
        """Unregister a channel type."""
        self._registry.pop(channel_type, None)

    def create(self, channel_type: ChannelType, **kwargs: Any) -> Channel:
        """Create a channel instance for the given type."""
        cls = self._registry.get(channel_type)
        if cls is None:
            raise KeyError(f"No channel registered for {channel_type}")
        return cls(**kwargs)

    def list_registered(self) -> list[ChannelType]:
        """List all registered channel types."""
        return list(self._registry.keys())

    def is_registered(self, channel_type: ChannelType) -> bool:
        """Check if a channel type is registered."""
        return channel_type in self._registry
