"""Gateway WebSocket server implementation."""

from __future__ import annotations

import asyncio
import json
import uuid
from collections.abc import Callable, Coroutine
from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Any

import structlog
import websockets
from websockets.asyncio.server import ServerConnection

from openclaw.infra import DEFAULT_HOST, DEFAULT_PORT, GatewayError
from openclaw.types import Event

logger = structlog.get_logger(__name__)


@dataclass
class ClientConnection:
    id: str
    websocket: ServerConnection
    connected_at: datetime = field(default_factory=lambda: datetime.now(UTC))
    last_ping: datetime = field(default_factory=lambda: datetime.now(UTC))

    @property
    def remote_address(self) -> str:
        return getattr(self.websocket, "remote_address", "unknown")


class GatewayServer:
    def __init__(
        self,
        host: str = DEFAULT_HOST,
        port: int = DEFAULT_PORT,
        heartbeat_timeout: int = 30,
        on_event: Callable[[dict[str, Any]], Coroutine[Any, Any, None]] | None = None,
    ) -> None:
        self.host = host
        self.port = port
        self.heartbeat_timeout = heartbeat_timeout
        self.on_event = on_event

        self._server: Any | None = None
        self._connections: dict[str, ClientConnection] = {}
        self._message_queue: asyncio.Queue[dict[str, Any]] = asyncio.Queue()
        self._heartbeat_task: asyncio.Task[None] | None = None
        self._is_running = False
        self._shutdown_event = asyncio.Event()

    @property
    def is_running(self) -> bool:
        return self._is_running

    @property
    def connections(self) -> dict[str, ClientConnection]:
        return self._connections

    async def start(self) -> None:
        if self._is_running:
            raise RuntimeError("Server is already running")

        self._server = await websockets.serve(
            self._handle_connection,
            self.host,
            self.port,
        )
        self._is_running = True
        self._shutdown_event.clear()
        self._heartbeat_task = asyncio.create_task(self._heartbeat_loop())
        logger.info("gateway_server_started", host=self.host, port=self.port)

    async def stop(self) -> None:
        if not self._is_running:
            return

        self._shutdown_event.set()

        if self._heartbeat_task:
            self._heartbeat_task.cancel()
            try:
                await self._heartbeat_task
            except asyncio.CancelledError:
                pass
            self._heartbeat_task = None

        for conn_id, conn in list(self._connections.items()):
            try:
                await conn.websocket.close()
            except Exception:
                pass
            await self._emit_event("disconnect", {"connection_id": conn_id})

        self._connections.clear()

        if self._server:
            self._server.close()
            await self._server.wait_closed()
            self._server = None

        self._is_running = False
        logger.info("gateway_server_stopped")

    async def broadcast(self, event: Event) -> None:
        message = event.model_dump_json()
        disconnected = []

        for conn_id, conn in self._connections.items():
            try:
                await conn.websocket.send(message)
            except websockets.ConnectionClosed:
                disconnected.append(conn_id)

        for conn_id in disconnected:
            await self._remove_connection(conn_id)

    async def send_to(self, connection_id: str, event: Event) -> None:
        if connection_id not in self._connections:
            raise GatewayError(f"Connection {connection_id} not found")

        conn = self._connections[connection_id]
        try:
            await conn.websocket.send(event.model_dump_json())
        except websockets.ConnectionClosed:
            await self._remove_connection(connection_id)
            raise GatewayError(f"Connection {connection_id} was closed")

    def get_pending_messages(self) -> list[dict[str, Any]]:
        messages = []
        while not self._message_queue.empty():
            try:
                messages.append(self._message_queue.get_nowait())
            except asyncio.QueueEmpty:
                break
        return messages

    async def __aenter__(self) -> GatewayServer:
        await self.start()
        return self

    async def __aexit__(self, *args: Any) -> None:
        await self.stop()

    async def _handle_connection(self, websocket: ServerConnection) -> None:
        conn_id = str(uuid.uuid4())
        conn = ClientConnection(id=conn_id, websocket=websocket)
        self._connections[conn_id] = conn

        await self._emit_event("connect", {"connection_id": conn_id})
        logger.info("client_connected", connection_id=conn_id)

        try:
            async for message in websocket:
                conn.last_ping = datetime.now(UTC)
                await self._handle_message(conn_id, message)
        except websockets.ConnectionClosed:
            pass
        finally:
            await self._remove_connection(conn_id)

    async def _handle_message(self, connection_id: str, message: str | bytes) -> None:
        data: dict[str, Any]
        message_str = message.decode("utf-8") if isinstance(message, bytes) else message

        try:
            data = json.loads(message_str)
        except json.JSONDecodeError:
            logger.warning("invalid_json_message", connection_id=connection_id, raw=message_str[:200])
            data = {"raw": message_str}

        await self._message_queue.put(
            {"connection_id": connection_id, "data": data}
        )
        await self._emit_event(
            "message",
            {"connection_id": connection_id, "data": data},
        )

    async def _remove_connection(self, connection_id: str) -> None:
        if connection_id in self._connections:
            del self._connections[connection_id]
            await self._emit_event("disconnect", {"connection_id": connection_id})
            logger.info("client_disconnected", connection_id=connection_id)

    async def _emit_event(self, event_type: str, data: dict[str, Any]) -> None:
        if self.on_event:
            try:
                await self.on_event({"type": event_type, **data})
            except Exception as e:
                logger.error("event_callback_error", error=str(e))

    async def _heartbeat_loop(self) -> None:
        while not self._shutdown_event.is_set():
            try:
                await asyncio.sleep(self.heartbeat_timeout)
                await self._check_connections()
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error("heartbeat_error", error=str(e))

    async def _check_connections(self) -> None:
        now = datetime.now(UTC)
        timed_out = []

        for conn_id, conn in self._connections.items():
            elapsed = (now - conn.last_ping).total_seconds()
            if elapsed > self.heartbeat_timeout * 2:
                timed_out.append(conn_id)

        for conn_id in timed_out:
            logger.warning("connection_timeout", connection_id=conn_id)
            await self._remove_connection(conn_id)
