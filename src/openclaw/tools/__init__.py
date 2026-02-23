"""Tool registry and built-in tools for OpenClaw."""

from typing import Any, Callable, Awaitable
import pi_agent
import pi_coding


ToolFunc = Callable[[dict[str, Any]], Awaitable[Any]]


class ToolRegistry:
    def __init__(self):
        self._tools: dict[str, pi_agent.AgentTool] = {}
        self._handlers: dict[str, ToolFunc] = {}

    def register(self, tool: pi_agent.AgentTool, handler: ToolFunc) -> None:
        self._tools[tool.name] = tool
        self._handlers[tool.name] = handler

    def unregister(self, name: str) -> None:
        self._tools.pop(name, None)
        self._handlers.pop(name, None)

    def get(self, name: str) -> pi_agent.AgentTool | None:
        return self._tools.get(name)

    def list(self) -> list[pi_agent.AgentTool]:
        return list(self._tools.values())

    def get_handler(self, name: str) -> ToolFunc | None:
        return self._handlers.get(name)

    async def execute(self, name: str, params: dict[str, Any]) -> Any:
        handler = self._handlers.get(name)
        if handler is None:
            raise ValueError(f"Tool '{name}' not found")
        return await handler(params)


_global_registry = ToolRegistry()


def get_registry() -> ToolRegistry:
    return _global_registry


def register_tool(tool: pi_agent.AgentTool, handler: ToolFunc) -> None:
    _global_registry.register(tool, handler)


def list_tools() -> list[pi_agent.AgentTool]:
    return _global_registry.list()


async def execute_tool(name: str, params: dict[str, Any]) -> Any:
    return await _global_registry.execute(name, params)


def create_channel_send_tool() -> pi_agent.AgentTool:
    return pi_agent.create_tool(
        name="channel_send",
        description="Send a message to a chat channel",
        parameters={
            "type": "object",
            "properties": {
                "channel": {"type": "string", "description": "Channel ID"},
                "message": {"type": "string", "description": "Message text"},
            },
            "required": ["channel", "message"],
        },
    )


async def channel_send_handler(params: dict[str, Any]) -> Any:
    return {"status": "sent", "channel": params["channel"], "message": params["message"]}


def create_memory_store_tool() -> pi_agent.AgentTool:
    return pi_agent.create_tool(
        name="memory_store",
        description="Store information to memory",
        parameters={
            "type": "object",
            "properties": {
                "key": {"type": "string", "description": "Memory key"},
                "value": {"type": "string", "description": "Value to store"},
            },
            "required": ["key", "value"],
        },
    )


async def memory_store_handler(params: dict[str, Any]) -> Any:
    return {"status": "stored", "key": params["key"]}


def create_memory_search_tool() -> pi_agent.AgentTool:
    return pi_agent.create_tool(
        name="memory_search",
        description="Search memory for relevant information",
        parameters={
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Search query"},
                "limit": {"type": "integer", "description": "Max results", "default": 5},
            },
            "required": ["query"],
        },
    )


async def memory_search_handler(params: dict[str, Any]) -> Any:
    return {"results": [], "query": params["query"]}


def load_builtin_tools() -> None:
    coding_tools = pi_coding.get_coding_tools()
    for tool in coding_tools:
        if tool.name not in _global_registry._tools:
            def make_handler(t: pi_agent.AgentTool):
                async def handler(params: dict[str, Any]) -> Any:
                    return {"tool": t.name, "executed": True}
                return handler
            _global_registry.register(tool, make_handler(tool))

    register_tool(create_channel_send_tool(), channel_send_handler)
    register_tool(create_memory_store_tool(), memory_store_handler)
    register_tool(create_memory_search_tool(), memory_search_handler)
