"""Tests for node host module."""

import pytest

from openclaw.node import NodeError, NodeHost, NodeInfo, NodeMessage


class TestNodeHost:
    @pytest.mark.asyncio
    async def test_init(self) -> None:
        host = NodeHost()
        assert host.node_count == 0

    @pytest.mark.asyncio
    async def test_register_node(self) -> None:
        host = NodeHost()
        node = NodeInfo(
            node_id="test-1",
            name="Test Node",
            node_type="sensor",
        )
        await host.register_node(node)
        assert host.node_count == 1

    @pytest.mark.asyncio
    async def test_register_duplicate_node_raises(self) -> None:
        host = NodeHost()
        node = NodeInfo(
            node_id="test-1",
            name="Test Node",
            node_type="sensor",
        )
        await host.register_node(node)
        with pytest.raises(NodeError, match="already registered"):
            await host.register_node(node)

    @pytest.mark.asyncio
    async def test_unregister_node(self) -> None:
        host = NodeHost()
        node = NodeInfo(
            node_id="test-1",
            name="Test Node",
            node_type="sensor",
        )
        await host.register_node(node)
        await host.unregister_node("test-1")
        assert host.node_count == 0

    @pytest.mark.asyncio
    async def test_unregister_nonexistent_node_raises(self) -> None:
        host = NodeHost()
        with pytest.raises(NodeError, match="not found"):
            await host.unregister_node("nonexistent")

    @pytest.mark.asyncio
    async def test_get_node(self) -> None:
        host = NodeHost()
        node = NodeInfo(
            node_id="test-1",
            name="Test Node",
            node_type="sensor",
        )
        await host.register_node(node)
        result = await host.get_node("test-1")
        assert result is not None
        assert result.node_id == "test-1"

    @pytest.mark.asyncio
    async def test_get_node_not_found(self) -> None:
        host = NodeHost()
        result = await host.get_node("nonexistent")
        assert result is None

    @pytest.mark.asyncio
    async def test_get_nodes(self) -> None:
        host = NodeHost()
        await host.register_node(NodeInfo("test-1", "Node 1", "sensor"))
        await host.register_node(NodeInfo("test-2", "Node 2", "actuator"))
        nodes = await host.get_nodes()
        assert len(nodes) == 2

    @pytest.mark.asyncio
    async def test_get_nodes_by_type(self) -> None:
        host = NodeHost()
        await host.register_node(NodeInfo("test-1", "Node 1", "sensor"))
        await host.register_node(NodeInfo("test-2", "Node 2", "sensor"))
        await host.register_node(NodeInfo("test-3", "Node 3", "actuator"))
        sensors = await host.get_nodes_by_type("sensor")
        assert len(sensors) == 2

    @pytest.mark.asyncio
    async def test_send_to_nonexistent_node(self) -> None:
        host = NodeHost()
        message = NodeMessage(
            node_id="nonexistent",
            message_type="test",
        )
        result = await host.send_to_node("nonexistent", message)
        assert result is False

    @pytest.mark.asyncio
    async def test_broadcast(self) -> None:
        host = NodeHost()
        await host.register_node(NodeInfo("test-1", "Node 1", "sensor"))
        await host.register_node(NodeInfo("test-2", "Node 2", "sensor"))
        message = NodeMessage(
            node_id="broadcast",
            message_type="test",
        )
        count = await host.broadcast(message)
        assert count == 2
