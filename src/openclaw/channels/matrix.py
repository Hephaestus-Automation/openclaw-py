"""Matrix Channel implementation using matrix-nio."""

from __future__ import annotations

import asyncio
from typing import Any, AsyncIterator

from openclaw.channels import Channel, Message
from openclaw.types import ChannelType


class MatrixChannel(Channel):
    """Matrix channel implementation using matrix-nio."""

    def __init__(
        self,
        homeserver: str,
        user_id: str,
        access_token: str | None = None,
        password: str | None = None,
        room_id: str | None = None,
    ) -> None:
        self.homeserver = homeserver
        self.user_id = user_id
        self.access_token = access_token
        self.password = password
        self.room_id = room_id
        self._connected = False
        self._receive_queue: asyncio.Queue = asyncio.Queue()
        self._client = None

    async def connect(self) -> None:
        if self._connected:
            return

        try:
            from nio import AsyncClient  # type: ignore

            self._client = AsyncClient(self.homeserver, self.user_id)  # type: ignore

            if self.access_token:
                self._client.access_token = self.access_token
            elif self.password:
                await self._client.login(self.password)

            # Sync to get initial state
            await self._client.sync(timeout=30000)

            # Start background sync loop
            asyncio.create_task(self._sync_loop())
            self._connected = True
        except Exception:
            self._connected = False

    async def _sync_loop(self) -> None:
        """Background sync loop for receiving messages."""
        if not self._client:
            return

        try:
            while self._connected:
                sync_response = await self._client.sync(timeout=30000)
                # Process room events
                for room_id, room in sync_response.rooms.join.items():  # type: ignore
                    for event in room.timeline.events:  # type: ignore
                        if event.type == "m.room.message":
                            msg = self._map_matrix_event(event, room_id)
                            await self._receive_queue.put(msg)
        except asyncio.CancelledError:
            pass
        except Exception:
            pass

    async def disconnect(self) -> None:
        self._connected = False
        if self._client:
            try:
                await self._client.close()
            except Exception:
                pass
            self._client = None

    async def send(self, message: Message) -> None:
        if not self._client or not self.room_id:
            return

        try:
            content = {"msgtype": "m.text", "body": message.text}

            # Handle media
            if "media_url" in message.metadata:
                msgtype = message.metadata.get("media_type", "m.image")
                content = {
                    "msgtype": msgtype,
                    "url": message.metadata["media_url"],
                    "body": message.text or "media",
                }

            await self._client.room_send(
                room_id=self.room_id,
                message_type="m.room.message",
                content=content,
            )
        except Exception:
            pass

    async def receive(self) -> AsyncIterator[Message]:
        while True:
            m = await self._receive_queue.get()
            yield m

    def get_me(self) -> str:
        return self.user_id

    def get_chat(self) -> str:
        return self.room_id or ""

    def _map_matrix_event(self, event, room_id: str) -> Message:
        content = event.content or {}
        body = content.get("body", "")
        msgtype = content.get("msgtype", "m.text")

        metadata: dict[str, Any] = {
            "room_id": room_id,
            "msgtype": msgtype,
        }

        if msgtype in ("m.image", "m.video", "m.audio", "m.file"):
            metadata["media_url"] = content.get("url")

        return Message(
            id=event.event_id,
            text=body,
            channel=ChannelType.MATRIX,
            sender=event.sender,
            metadata=metadata,
        )

    async def inject_mock_event(self, event, room_id: str) -> None:
        """Inject a mock event for testing."""
        m = self._map_matrix_event(event, room_id)
        await self._receive_queue.put(m)
