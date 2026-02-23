from __future__ import annotations

import asyncio
from datetime import datetime
from typing import AsyncIterator, Optional

from openclaw.types import ChannelType
from openclaw.channels import Channel


class TelegramChannel(Channel):
    def __init__(
        self,
        token: str,
        mode: str = "polling",
        webhook_url: Optional[str] = None,
        chat_id: Optional[str | int] = None,
    ) -> None:
        self.token = token
        self.mode = mode
        self.webhook_url = webhook_url
        self._connected = False
        self._polling_task: Optional[asyncio.Task] = None
        self._receive_queue: asyncio.Queue = asyncio.Queue()
        self._bot_username: str = ""
        self._chat_id = chat_id
        self._last_sent: Optional[object] = None
        self._aiogram_available: bool = False

    async def connect(self) -> None:
        if self._connected:
            return
        self._connected = True
        try:
            from aiogram import Bot, Dispatcher  # type: ignore
            self._aiogram_available = True
            self._bot = Bot(token=self.token)  # type: ignore
            self._dp = Dispatcher(self._bot)  # type: ignore
            if hasattr(self._bot, "get_me"):
                me = await self._bot.get_me()  # type: ignore
                self._bot_username = getattr(me, "username", "") or ""
        except Exception:
            self._aiogram_available = False
        if self.mode == "polling" and self._connected:
            async def _poll_loop():
                try:
                    while self._connected:
                        await asyncio.sleep(0.1)
                except asyncio.CancelledError:
                    pass
            self._polling_task = asyncio.create_task(_poll_loop())
        if self.webhook_url and self.mode == "webhook":  # pragma: no cover
            pass

    async def disconnect(self) -> None:
        self._connected = False
        if self._polling_task:
            self._polling_task.cancel()
            try:
                await self._polling_task
            except asyncio.CancelledError:
                pass
            except Exception:
                pass
        bot = getattr(self, "_bot", None)
        if bot is not None:
            close = getattr(bot, "close", None)
            if callable(close):
                try:
                    await close()  # type: ignore
                except Exception:
                    pass

    async def send(self, message: "Message") -> None:
        self._last_sent = message
        return

    async def receive(self) -> AsyncIterator["Message"]:
        while True:
            m = await self._receive_queue.get()
            yield m

    def get_me(self) -> str:
        return self._bot_username or ""

    def get_chat(self) -> str:
        return str(self._chat_id) if self._chat_id is not None else ""

    def _tele_to_openclaw(self, tele_msg) -> "Message":
        from datetime import datetime as _dt
        from openclaw.channels import Message  # type: ignore
        text = getattr(tele_msg, "text", None)
        if text is None:
            text = getattr(tele_msg, "caption", "")
        sender = "unknown"
        from_user = getattr(tele_msg, "from_user", None)
        if from_user is not None:
            sender = getattr(from_user, "username", None) or getattr(from_user, "first_name", "") or "unknown"
        chat = getattr(tele_msg, "chat", None)
        chat_id = getattr(chat, "id", None) if chat is not None else None
        if chat_id is None:
            chat_id = self._chat_id
        msg_id = getattr(tele_msg, "message_id", None)
        ts = getattr(tele_msg, "date", None) or _dt.utcnow()
        metadata: dict[str, object] = {}
        for attr in ("photo", "video", "document", "caption", "reply_markup"):
            if hasattr(tele_msg, attr) and getattr(tele_msg, attr) is not None:
                metadata[attr] = True
        return Message(
            id=str(msg_id) if msg_id is not None else f"tele-{ts.timestamp()}",
            text=text or "",
            channel=ChannelType.TELEGRAM,
            sender=sender,
            timestamp=ts,
            metadata=metadata,
        )

    async def inject_telegram_message(self, tele_msg) -> None:
        m = self._tele_to_openclaw(tele_msg)
        await self._receive_queue.put(m)
