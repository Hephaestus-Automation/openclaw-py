"""Slack Channel implementation using slack-sdk Socket Mode."""

from __future__ import annotations

import asyncio
from typing import Any, AsyncIterator

from openclaw.channels import Channel, Message
from openclaw.types import ChannelType


class SlackChannel(Channel):
    """Slack channel implementation using slack-sdk Socket Mode."""

    def __init__(
        self,
        token: str,
        app_token: str | None = None,
        channel_id: str | None = None,
    ) -> None:
        self.token = token
        self.app_token = app_token
        self.channel_id = channel_id
        self._connected = False
        self._receive_queue: asyncio.Queue = asyncio.Queue()
        self._me_id: str = ""
        self._web_client = None
        self._socket_client = None

    async def connect(self) -> None:
        if self._connected:
            return

        try:
            from slack_sdk.web.async_client import AsyncWebClient  # type: ignore
            from slack_sdk.socket_mode.aiohttp import SocketModeClient  # type: ignore

            self._web_client = AsyncWebClient(token=self.token)  # type: ignore

            if self.app_token:
                self._socket_client = SocketModeClient(  # type: ignore
                    app_token=self.app_token,
                    web_client=self._web_client,
                )

                async def process_message(client, req):  # type: ignore
                    event = req.payload.get("event", {})
                    if event.get("type") == "message":
                        msg = self._map_slack_event(event)
                        await self._receive_queue.put(msg)
                    await req.ack()

                self._socket_client.socket_mode_request_listeners.append(process_message)  # type: ignore
                # Start in background
                asyncio.create_task(self._socket_client.connect())

            # Get bot info
            auth = await self._web_client.auth_test()
            self._me_id = auth.get("user_id", "")
            self._connected = True
        except Exception:
            self._connected = False

    async def disconnect(self) -> None:
        self._connected = False
        if self._socket_client:
            try:
                await self._socket_client.close()
            except Exception:
                pass
            self._socket_client = None
        self._web_client = None

    async def send(self, message: Message) -> None:
        if not self._web_client or not self.channel_id:
            return

        try:
            blocks = message.metadata.get("blocks")
            if blocks:
                await self._web_client.chat_postMessage(
                    channel=self.channel_id,
                    text=message.text,
                    blocks=blocks,
                )
            else:
                await self._web_client.chat_postMessage(
                    channel=self.channel_id,
                    text=message.text,
                )
        except Exception:
            pass

    async def receive(self) -> AsyncIterator[Message]:
        while True:
            m = await self._receive_queue.get()
            yield m

    def get_me(self) -> str:
        return self._me_id

    def get_chat(self) -> str:
        return self.channel_id or ""

    def _map_slack_event(self, event: dict[str, Any]) -> Message:
        ts = event.get("ts", "")
        text = event.get("text", "")
        user = event.get("user", "unknown")
        channel = event.get("channel", "")

        metadata: dict[str, Any] = {
            "slack_channel": channel,
        }
        if "thread_ts" in event:
            metadata["thread_ts"] = event["thread_ts"]

        return Message(
            id=ts,
            text=text,
            channel=ChannelType.SLACK,
            sender=user,
            metadata=metadata,
        )

    async def inject_mock_event(self, event: dict[str, Any]) -> None:
        """Inject a mock event for testing."""
        m = self._map_slack_event(event)
        await self._receive_queue.put(m)
