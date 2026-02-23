"""WhatsApp Channel stub using official WhatsApp Business API (stub).

This stub defines the interface and placeholders necessary for a full
integration that would use the official WhatsApp Business API (no scraping).
"""

from __future__ import annotations

from typing import AsyncIterator

from openclaw.channels import Channel, Message
from openclaw.types import ChannelType


class WhatsAppChannel(Channel):
    """Stub implementation of a WhatsApp channel for OpenClaw.

    This class follows the Channel ABC interface. A full implementation would:
    - Establish a secure connection to the WhatsApp Business API (official API only)
    - Authenticate and manage access tokens/credentials securely
    - Send messages via the WhatsApp API endpoints
    - Receive messages/events via webhooks or long-polling mechanisms
    - Handle retries, rate limits, and error codes
    - Provide proper chat/context identifiers and a stable get_me/get_chat contract
    - Respect privacy and platform terms of service
    """

    async def connect(self) -> None:
        """Establish a connection to the WhatsApp Business API (stub)."""
        raise NotImplementedError("WhatsAppChannel.connect is not implemented in the stub.")

    async def disconnect(self) -> None:
        """Terminate the connection to the WhatsApp Business API (stub)."""
        raise NotImplementedError("WhatsAppChannel.disconnect is not implemented in the stub.")

    async def send(self, message: Message) -> None:
        """Send a message via WhatsApp Business API (stub)."""
        raise NotImplementedError("WhatsAppChannel.send is not implemented in the stub.")

    async def receive(self) -> AsyncIterator[Message]:
        """Async iterator for incoming WhatsApp messages (stub)."""
        if False:
            yield  # pragma: no cover

    def get_me(self) -> str:
        """Return bot/user identifier for this WhatsApp channel (stub)."""
        return "whatsapp-bot"

    def get_chat(self) -> str:
        """Return chat/context identifier for this WhatsApp channel (stub)."""
        return "whatsapp-chat"
