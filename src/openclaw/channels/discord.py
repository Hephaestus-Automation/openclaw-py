"""Discord Channel implementation using nextcord."""

from __future__ import annotations

import asyncio
from typing import AsyncIterator

from openclaw.channels import Channel, Message
from openclaw.types import ChannelType


class DiscordChannel(Channel):
    """Discord channel implementation using nextcord."""

    def __init__(
        self,
        token: str,
        channel_id: int | None = None,
    ) -> None:
        self.token = token
        self.channel_id = channel_id
        self._connected = False
        self._receive_queue: asyncio.Queue = asyncio.Queue()
        self._me_name: str = ""
        self._client = None

    async def connect(self) -> None:
        if self._connected:
            return

        try:
            import nextcord  # type: ignore

            self._client = nextcord.Client()  # type: ignore

            @self._client.event
            async def on_ready():  # type: ignore
                if self._client and self._client.user:
                    self._me_name = str(self._client.user.name)

            @self._client.event
            async def on_message(message):  # type: ignore
                # Ignore bot messages to prevent loops
                if message.author.bot:
                    return
                mapped = self._map_discord_message(message)
                await self._receive_queue.put(mapped)

            # Start client in background
            asyncio.create_task(self._client.start(self.token))
            self._connected = True
        except Exception:
            self._connected = False

    async def disconnect(self) -> None:
        self._connected = False
        if self._client:
            try:
                await self._client.close()
            except Exception:
                pass
            self._client = None

    async def send(self, message: Message) -> None:
        if not self._client or not self.channel_id:
            return

        try:
            channel = await self._client.fetch_channel(self.channel_id)
            if channel:
                embed_data = message.metadata.get("embed")
                if embed_data:
                    import nextcord  # type: ignore
                    embed = nextcord.Embed(  # type: ignore
                        title=embed_data.get("title"),
                        description=embed_data.get("description"),
                    )
                    await channel.send(content=message.text, embed=embed)
                else:
                    await channel.send(content=message.text)
        except Exception:
            pass

    async def receive(self) -> AsyncIterator[Message]:
        while True:
            m = await self._receive_queue.get()
            yield m

    def get_me(self) -> str:
        return self._me_name

    def get_chat(self) -> str:
        return str(self.channel_id) if self.channel_id else ""

    def _map_discord_message(self, discord_msg) -> Message:
        sender = "unknown"
        if hasattr(discord_msg, "author") and discord_msg.author:
            sender = str(discord_msg.author.name)

        metadata: dict = {}
        if hasattr(discord_msg, "embeds") and discord_msg.embeds:
            metadata["has_embeds"] = True

        return Message(
            id=str(discord_msg.id),
            text=str(discord_msg.content),
            channel=ChannelType.DISCORD,
            sender=sender,
            metadata=metadata,
        )

    async def inject_mock_message(self, discord_msg) -> None:
        """Inject a mock message for testing."""
        m = self._map_discord_message(discord_msg)
        await self._receive_queue.put(m)
