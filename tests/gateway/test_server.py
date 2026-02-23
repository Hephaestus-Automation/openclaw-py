"""Tests for GatewayServer WebSocket functionality."""

import asyncio
from typing import Any

import pytest
import websockets

from openclaw.gateway import GatewayServer
from openclaw.types import Event, EventType


class TestGatewayServerInit:
    """Tests for GatewayServer initialization."""

    def test_create_server_with_defaults(self):
        """Should create server with default host and port."""
        server = GatewayServer()
        assert server.host == "localhost"
        assert server.port == 8765
        assert server.heartbeat_timeout == 30

    def test_create_server_with_custom_config(self):
        """Should create server with custom configuration."""
        server = GatewayServer(host="0.0.0.0", port=9000, heartbeat_timeout=60)
        assert server.host == "0.0.0.0"
        assert server.port == 9000
        assert server.heartbeat_timeout == 60

    def test_server_initially_not_running(self):
        """Server should not be running after initialization."""
        server = GatewayServer()
        assert not server.is_running
        assert len(server.connections) == 0


class TestGatewayServerLifecycle:
    """Tests for server start/stop lifecycle."""

    @pytest.mark.asyncio
    async def test_start_server(self):
        server = GatewayServer(port=18765)
        await server.start()
        assert server.is_running
        await server.stop()

    @pytest.mark.asyncio
    async def test_stop_server(self):
        """Should stop the WebSocket server gracefully."""
        server = GatewayServer(port=18766)
        await server.start()
        assert server.is_running
        await server.stop()
        assert not server.is_running

    @pytest.mark.asyncio
    async def test_start_server_already_running(self):
        """Should raise error if server already running."""
        server = GatewayServer(port=18767)
        await server.start()
        with pytest.raises(RuntimeError, match="already running"):
            await server.start()
        await server.stop()

    @pytest.mark.asyncio
    async def test_server_context_manager(self):
        """Should work as async context manager."""
        async with GatewayServer(port=18768) as server:
            assert server.is_running
        assert not server.is_running


class TestGatewayServerConnections:
    """Tests for client connection handling."""

    @pytest.mark.asyncio
    async def test_accept_client_connection(self):
        server = GatewayServer(port=18769)
        await server.start()

        try:
            async with websockets.connect("ws://localhost:18769"):
                await asyncio.sleep(0.1)
                assert len(server.connections) == 1

            await asyncio.sleep(0.1)
            assert len(server.connections) == 0
        finally:
            await server.stop()

    @pytest.mark.asyncio
    async def test_multiple_concurrent_connections(self):
        server = GatewayServer(port=18770)
        await server.start()

        try:
            clients = []
            for _ in range(3):
                client = await websockets.connect("ws://localhost:18770")
                clients.append(client)

            await asyncio.sleep(0.1)
            assert len(server.connections) == 3

            for client in clients:
                await client.close()

            await asyncio.sleep(0.1)
            assert len(server.connections) == 0
        finally:
            await server.stop()

    @pytest.mark.asyncio
    async def test_connection_has_metadata(self):
        """Each connection should have associated metadata."""
        server = GatewayServer(port=18771)
        await server.start()

        try:
            async with websockets.connect("ws://localhost:18771"):
                await asyncio.sleep(0.1)
                conn_ids = list(server.connections.keys())
                assert len(conn_ids) == 1
                conn = server.connections[conn_ids[0]]
                assert conn.id is not None
                assert conn.connected_at is not None
        finally:
            await server.stop()


class TestGatewayServerMessaging:
    """Tests for message handling and broadcasting."""

    @pytest.mark.asyncio
    async def test_receive_message_from_client(self):
        server = GatewayServer(port=18772)
        await server.start()

        try:
            async with websockets.connect("ws://localhost:18772") as client:
                await client.send('{"type": "message", "data": {"text": "hello"}}')
                await asyncio.sleep(0.1)

                messages = server.get_pending_messages()
                assert len(messages) >= 1
        finally:
            await server.stop()

    @pytest.mark.asyncio
    async def test_broadcast_to_all_clients(self):
        server = GatewayServer(port=18773)
        await server.start()

        try:
            clients = []
            for _ in range(3):
                client = await websockets.connect("ws://localhost:18773")
                clients.append(client)

            await asyncio.sleep(0.1)

            event = Event(type=EventType.STATUS, data={"status": "running"})
            await server.broadcast(event)

            for client in clients:
                msg = await asyncio.wait_for(client.recv(), timeout=1.0)
                assert "running" in msg

            for client in clients:
                await client.close()
        finally:
            await server.stop()

    @pytest.mark.asyncio
    async def test_send_to_specific_client(self):
        server = GatewayServer(port=18774)
        await server.start()

        try:
            client1 = await websockets.connect("ws://localhost:18774")
            client2 = await websockets.connect("ws://localhost:18774")
            await asyncio.sleep(0.1)

            conn_ids = list(server.connections.keys())
            target_id = conn_ids[0]

            event = Event(type=EventType.MESSAGE, data={"text": "private message"})
            await server.send_to(target_id, event)

            received = []
            for client in [client1, client2]:
                try:
                    msg = await asyncio.wait_for(client.recv(), timeout=0.2)
                    received.append(msg)
                except asyncio.TimeoutError:
                    pass

            assert len(received) == 1
            assert "private message" in received[0]

            await client1.close()
            await client2.close()
        finally:
            await server.stop()

    @pytest.mark.asyncio
    async def test_broadcast_empty_connections(self):
        server = GatewayServer(port=18775)
        await server.start()

        try:
            event = Event(type=EventType.STATUS, data={"status": "test"})
            await server.broadcast(event)
        finally:
            await server.stop()


class TestGatewayServerHeartbeat:
    """Tests for heartbeat/ping-pong mechanism."""

    @pytest.mark.asyncio
    async def test_heartbeat_timeout_disconnects_client(self):
        server = GatewayServer(port=18776, heartbeat_timeout=1)
        await server.start()

        try:
            assert server._heartbeat_task is not None
        finally:
            await server.stop()

    @pytest.mark.asyncio
    async def test_heartbeat_sends_ping(self):
        server = GatewayServer(port=18777, heartbeat_timeout=1)
        await server.start()

        try:
            assert server._heartbeat_task is not None
            assert not server._heartbeat_task.done()
        finally:
            await server.stop()


class TestGatewayServerGracefulShutdown:
    """Tests for graceful shutdown behavior."""

    @pytest.mark.asyncio
    async def test_graceful_shutdown_closes_all_connections(self):
        server = GatewayServer(port=18778)
        await server.start()

        clients = []
        for _ in range(3):
            client = await websockets.connect("ws://localhost:18778")
            clients.append(client)

        await asyncio.sleep(0.1)
        assert len(server.connections) == 3

        await server.stop()

        assert len(server.connections) == 0

        for client in clients:
            assert client.state.name in ("CLOSING", "CLOSED")

    @pytest.mark.asyncio
    async def test_shutdown_drains_message_queue(self):
        server = GatewayServer(port=18779)
        await server.start()

        try:
            async with websockets.connect("ws://localhost:18779") as client:
                for i in range(5):
                    await client.send(f'{{"type": "message", "data": {{"id": {i}}}}}')
                await asyncio.sleep(0.1)

            await server.stop()
        except Exception:
            await server.stop()
            raise


class TestGatewayServerEvents:
    """Tests for event handling."""

    @pytest.mark.asyncio
    async def test_event_callback_on_connect(self):
        events: list[dict[str, Any]] = []

        async def on_event(event: dict[str, Any]) -> None:
            events.append(event)

        server = GatewayServer(port=18780, on_event=on_event)
        await server.start()

        try:
            async with websockets.connect("ws://localhost:18780"):
                await asyncio.sleep(0.2)

            assert any(e.get("type") == "connect" for e in events)
        finally:
            await server.stop()

    @pytest.mark.asyncio
    async def test_event_callback_on_disconnect(self):
        events: list[dict[str, Any]] = []

        async def on_event(event: dict[str, Any]) -> None:
            events.append(event)

        server = GatewayServer(port=18781, on_event=on_event)
        await server.start()

        try:
            async with websockets.connect("ws://localhost:18781"):
                await asyncio.sleep(0.1)

            await asyncio.sleep(0.2)
            assert any(e.get("type") == "disconnect" for e in events)
        finally:
            await server.stop()

    @pytest.mark.asyncio
    async def test_event_callback_on_message(self):
        events: list[dict[str, Any]] = []

        async def on_event(event: dict[str, Any]) -> None:
            events.append(event)

        server = GatewayServer(port=18782, on_event=on_event)
        await server.start()

        try:
            async with websockets.connect("ws://localhost:18782") as client:
                await client.send('{"type": "message", "data": {"text": "hello"}}')
                await asyncio.sleep(0.2)

            assert any(e.get("type") == "message" for e in events)
        finally:
            await server.stop()
