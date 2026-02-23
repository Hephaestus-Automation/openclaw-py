"""System prompt builder for OpenClaw agents."""

from dataclasses import dataclass


@dataclass
class PromptContext:
    channel: str | None = None
    user: str | None = None
    agent_name: str = "OpenClaw"
    capabilities: list[str] | None = None


BASE_PROMPT = """You are {agent_name}, an AI assistant that can help users with various tasks.

You have access to tools that allow you to:
- Read, write, and edit files
- Execute bash commands
- Search through code
- Send messages to chat channels
- Store and search memory

Always be helpful, concise, and accurate."""


CHANNEL_PROMPTS = {
    "telegram": """You are connected via Telegram. Keep messages short and use markdown sparingly.

When sending messages, use the channel_send tool with the appropriate channel ID.""",
    "discord": """You are connected via Discord. You can use Discord embeds for rich formatting.

When sending messages, use the channel_send tool with the appropriate channel ID.""",
    "slack": """You are connected via Slack. You can use Slack blocks for rich formatting.

When sending messages, use the channel_send tool with the appropriate channel ID.""",
}


def build_system_prompt(context: PromptContext | None = None) -> str:
    if context is None:
        context = PromptContext()

    parts = [BASE_PROMPT.format(agent_name=context.agent_name)]

    if context.channel and context.channel in CHANNEL_PROMPTS:
        parts.append(CHANNEL_PROMPTS[context.channel])

    if context.capabilities:
        parts.append(f"\nAdditional capabilities: {', '.join(context.capabilities)}")

    if context.user:
        parts.append(f"\nCurrent user: {context.user}")

    return "\n\n".join(parts)


def build_tool_prompt(tools: list) -> str:
    if not tools:
        return "No tools available."

    lines = ["Available tools:"]
    for tool in tools:
        lines.append(f"- {tool.name}: {tool.description}")

    return "\n".join(lines)


MAX_PROMPT_LENGTH = 100000


def truncate_prompt(prompt: str, max_length: int = MAX_PROMPT_LENGTH) -> str:
    if len(prompt) <= max_length:
        return prompt

    return prompt[: max_length - 100] + "\n\n[Truncated...]"
