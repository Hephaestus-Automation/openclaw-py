"""Agent router for multi-agent management."""

import uuid
from dataclasses import dataclass, field
from typing import Any

import pi_ai

from openclaw.agents import AgentConfig, OpenClawAgent, create_agent
from openclaw.agents.prompts import PromptContext, build_system_prompt


@dataclass
class AgentInstance:
    id: str
    channel: str
    user_id: str
    agent: OpenClawAgent
    context: PromptContext = field(default_factory=PromptContext)


class AgentRouter:
    def __init__(self, default_model: pi_ai.Model | None = None):
        self._agents: dict[str, AgentInstance] = {}
        self._default_model = default_model or pi_ai.get_model("anthropic", "claude-sonnet-4-20250514")

    def _make_agent_id(self, channel: str, user_id: str) -> str:
        return f"{channel}:{user_id}"

    def get_agent(
        self,
        channel: str,
        user_id: str,
        system_prompt: str | None = None,
    ) -> AgentInstance:
        agent_id = self._make_agent_id(channel, user_id)

        if agent_id in self._agents:
            return self._agents[agent_id]

        context = PromptContext(channel=channel, user=user_id)
        prompt = system_prompt or build_system_prompt(context)

        agent = create_agent(
            model=self._default_model,
            system_prompt=prompt,
        )

        instance = AgentInstance(
            id=agent_id,
            channel=channel,
            user_id=user_id,
            agent=agent,
            context=context,
        )

        self._agents[agent_id] = instance
        return instance

    def remove_agent(self, channel: str, user_id: str) -> bool:
        agent_id = self._make_agent_id(channel, user_id)
        if agent_id in self._agents:
            del self._agents[agent_id]
            return True
        return False

    def list_agents(self) -> list[AgentInstance]:
        return list(self._agents.values())

    def get_agent_count(self) -> int:
        return len(self._agents)

    def clear(self) -> None:
        self._agents.clear()


_global_router: AgentRouter | None = None


def get_router() -> AgentRouter:
    global _global_router
    if _global_router is None:
        _global_router = AgentRouter()
    return _global_router


def set_router(router: AgentRouter) -> None:
    global _global_router
    _global_router = router
