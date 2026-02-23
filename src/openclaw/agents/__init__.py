"""Agent integration wrapper for pi-mono-agent."""

import asyncio
from dataclasses import dataclass, field
from typing import Any, AsyncGenerator, Callable

import pi_agent
import pi_ai


@dataclass
class AgentConfig:
    model: pi_ai.Model
    system_prompt: str = "You are a helpful AI assistant."
    max_iterations: int = 100
    temperature: float = 1.0
    thinking_level: pi_ai.ThinkingLevel | None = None


@dataclass
class AgentResponse:
    content: str
    tool_results: list[pi_agent.AgentToolResult] | None = None
    usage: pi_ai.Usage | None = None


class OpenClawAgent:
    def __init__(
        self,
        config: AgentConfig,
        tools: list[pi_agent.AgentTool] | None = None,
    ):
        self._config = config
        self._tools = tools or []
        self._agent: pi_agent.Agent | None = None

    def add_tool(self, tool: pi_agent.AgentTool) -> None:
        self._tools.append(tool)

    def remove_tool(self, name: str) -> None:
        self._tools = [t for t in self._tools if t.name != name]

    async def run(self, prompt: str) -> AgentResponse:
        if self._agent is None:
            self._agent = pi_agent.Agent(
                model=self._config.model,
                system_prompt=self._config.system_prompt,
                tools=self._tools,
                max_iterations=self._config.max_iterations,
                temperature=self._config.temperature,
                thinking_level=self._config.thinking_level,
            )

        result = await self._agent.run(prompt)

        return AgentResponse(
            content=result.content or "",
            tool_results=result.tool_results,
            usage=result.usage,
        )

    async def stream(self, prompt: str) -> AsyncGenerator[str, None]:
        if self._agent is None:
            self._agent = pi_agent.Agent(
                model=self._config.model,
                system_prompt=self._config.system_prompt,
                tools=self._tools,
                max_iterations=self._config.max_iterations,
                temperature=self._config.temperature,
                thinking_level=self._config.thinking_level,
            )

        async for delta in self._agent.stream(prompt):
            yield delta

    def reset(self) -> None:
        self._agent = None


def create_agent(
    model: pi_ai.Model,
    system_prompt: str = "You are a helpful AI assistant.",
    tools: list[pi_agent.AgentTool] | None = None,
    max_iterations: int = 100,
    temperature: float = 1.0,
) -> OpenClawAgent:
    config = AgentConfig(
        model=model,
        system_prompt=system_prompt,
        max_iterations=max_iterations,
        temperature=temperature,
    )
    return OpenClawAgent(config=config, tools=tools)


def get_builtin_tools() -> list[pi_agent.AgentTool]:
    return pi_agent.get_builtin_tools()
