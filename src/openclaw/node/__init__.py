"""Node host for device node management."""

from __future__ import annotations

import asyncio
from dataclasses import dataclass, field
from typing import Any, Callable

from openclaw.infra.errors import RuntimeError


class NodeError(RuntimeError):
    """Node-related error."""

    def __init__(self, message: str = "Node error") -> None:
        super().__init__(message)


@dataclass
class NodeInfo:
    """Information about a device node."""

    node_id: str
    name: str
    node_type: str
    capabilities: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class NodeMessage:
    """Message to/from a node."""

    node_id: str
    message_type: str
    payload: dict[str, Any] = field(default_factory=dict)


class NodeHost:
    """Host for managing device nodes."""

    def __init__(self) -> None:
        self._nodes: dict[str, NodeInfo] = {}
        self._handlers: dict[str, Callable[[NodeMessage], Any]] = {}
        self._lock = asyncio.Lock()

    async def register_node(self, node_info: NodeInfo) -> None:
        """Register a new node."""
        async with self._lock:
            if node_info.node_id in self._nodes:
                raise NodeError(f"Node {node_info.node_id} already registered")
            self._nodes[node_info.node_id] = node_info

    async def unregister_node(self, node_id: str) -> None:
        """Unregister a node."""
        async with self._lock:
            if node_id not in self._nodes:
                raise NodeError(f"Node {node_id} not found")
            del self._nodes[node_id]

    async def get_node(self, node_id: str) -> NodeInfo | None:
        """Get node info by ID."""
        async with self._lock:
            return self._nodes.get(node_id)

    async def get_nodes(self) -> list[NodeInfo]:
        """Get all registered nodes."""
        async with self._lock:
            return list(self._nodes.values())

    async def get_nodes_by_type(self, node_type: str) -> list[NodeInfo]:
        """Get nodes by type."""
        async with self._lock:
            return [
                node for node in self._nodes.values()
                if node.node_type == node_type
            ]

    async def send_to_node(self, node_id: str, message: NodeMessage) -> bool:
        """Send message to a node. Returns False if node not found."""
        async with self._lock:
            if node_id not in self._nodes:
                return False

        handler = self._handlers.get(node_id)
        if handler:
            handler(message)
        return True

    def register_handler(
        self,
        node_id: str,
        handler: Callable[[NodeMessage], Any],
    ) -> None:
        """Register a message handler for a node."""
        self._handlers[node_id] = handler

    def unregister_handler(self, node_id: str) -> None:
        """Unregister message handler for a node."""
        self._handlers.pop(node_id, None)

    async def broadcast(self, message: NodeMessage) -> int:
        """Broadcast message to all nodes. Returns count of nodes reached."""
        count = 0
        async with self._lock:
            node_ids = list(self._nodes.keys())

        for node_id in node_ids:
            if await self.send_to_node(node_id, message):
                count += 1
        return count

    @property
    def node_count(self) -> int:
        """Number of registered nodes."""
        return len(self._nodes)
