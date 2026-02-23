"""Tests for canvas host module."""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch

from openclaw.canvas import CanvasClient, CanvasError, CanvasHost


class TestCanvasHost:
    @pytest.mark.asyncio
    async def test_init(self) -> None:
        host = CanvasHost()
        assert host.host == "localhost"
        assert host.port == 8766
        assert host.client_count == 0
        assert not host.is_running

    @pytest.mark.asyncio
    async def test_init_with_custom_host_port(self) -> None:
        host = CanvasHost(host="0.0.0.0", port=9999)
        assert host.host == "0.0.0.0"
        assert host.port == 9999

    @pytest.mark.asyncio
    async def test_broadcast_with_no_clients(self) -> None:
        host = CanvasHost()
        await host.broadcast({"type": "test"})

    @pytest.mark.asyncio
    async def test_send_to_nonexistent_client(self) -> None:
        host = CanvasHost()
        result = await host.send_to("nonexistent", {"type": "test"})
        assert result is False

    @pytest.mark.asyncio
    async def test_client_count(self) -> None:
        host = CanvasHost()
        assert host.client_count == 0
