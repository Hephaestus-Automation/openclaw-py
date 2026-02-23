"""Canvas host for real-time visualization via WebSocket."""

from __future__ import annotations

import asyncio
import json
from dataclasses import dataclass, field
from typing import Any, Callable

import websockets
from websockets.server import WebSocketServer, WebSocketServerProtocol

from openclaw.infra.errors import RuntimeError


class CanvasError(RuntimeError):
    """Canvas-related error."""

    def __init__(self, message: str = "Canvas error") -> None:
        super().__init__(message)


@dataclass
class CanvasClient:
    """Connected canvas client."""

    id: str
    websocket: WebSocketServerProtocol
    metadata: dict[str, Any] = field(default_factory=dict)


class CanvasHost:
    """WebSocket host for canvas connections."""

    def __init__(self, host: str = "localhost", port: int = 8766) -> None:
        self.host = host
        self.port = port
        self._server: WebSocketServer | None = None
        self._clients: dict[str, CanvasClient] = {}
        self._shutdown_event = asyncio.Event()

    async def start(self) -> None:
        """Start the canvas host server."""
        self._server = await websockets.serve(
            self._handle_client,
            self.host,
            self.port,
        )

    async def stop(self) -> None:
        """Stop the canvas host server."""
        self._shutdown_event.set()

        # Close all client connections
        close_tasks = [
            asyncio.create_task(client.websocket.close())
            for client in self._clients.values()
        ]
        if close_tasks:
            await asyncio.gather(*close_tasks, return_exceptions=True)
        self._clients.clear()

        if self._server:
            self._server.close()
            await self._server.wait_closed()
            self._server = None

    async def _handle_client(self, websocket: WebSocketServerProtocol) -> None:
        """Handle a new client connection."""
        client_id = str(id(websocket))
        client = CanvasClient(
            id=client_id,
            websocket=websocket,
        )
        self._clients[client_id] = client

        try:
            async for message in websocket:
                await self._handle_message(client, message)
        except websockets.exceptions.ConnectionClosed:
            pass
        finally:
            del self._clients[client_id]

    async def _handle_message(self, client: CanvasClient, message: str) -> None:
        """Handle message from client."""
        try:
            data = json.loads(message)
            # Handle canvas commands
            if isinstance(data, dict) and "type" in data:
                await self._handle_command(client, data)
        except json.JSONDecodeError:
            await client.websocket.send(json.dumps({"error": "Invalid JSON"}))

    async def _handle_command(self, client: CanvasClient, data: dict[str, Any]) -> None:
        """Handle canvas command."""
        cmd_type = data.get("type")
        if cmd_type == "ping":
            await client.websocket.send(json.dumps({"type": "pong"}))

    async def broadcast(self, data: dict[str, Any]) -> None:
        """Broadcast data to all connected clients."""
        if not self._clients:
            return

        message = json.dumps(data)
        send_tasks = [
            asyncio.create_task(client.websocket.send(message))
            for client in self._clients.values()
        ]
        await asyncio.gather(*send_tasks, return_exceptions=True)

    async def send_to(self, client_id: str, data: dict[str, Any]) -> bool:
        """Send data to specific client. Returns False if client not found."""
        client = self._clients.get(client_id)
        if not client:
            return False

        try:
            await client.websocket.send(json.dumps(data))
            return True
        except websockets.exceptions.ConnectionClosed:
            return False

    @property
    def client_count(self) -> int:
        """Number of connected clients."""
        return len(self._clients)

    @property
    def is_running(self) -> bool:
        """Whether the server is running."""
        return self._server is not None
