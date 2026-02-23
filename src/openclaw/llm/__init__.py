"""LLM integration wrapper for pi-mono-ai."""

import os
from dataclasses import dataclass
from enum import Enum
from typing import Any, AsyncGenerator

import pi_ai


class Provider(str, Enum):
    """Supported LLM providers."""

    ANTHROPIC = "anthropic"
    OPENAI = "openai"
    GOOGLE = "google"
    OLLAMA = "ollama"
    OPENROUTER = "openrouter"
    MISTRAL = "mistral"
    XAI = "xai"


@dataclass
class LLMResponse:
    """Response from LLM completion."""

    content: str
    thinking: str | None = None
    tool_calls: list[pi_ai.ToolCall] | None = None
    stop_reason: pi_ai.StopReason | None = None
    usage: pi_ai.Usage | None = None


class LLM:
    """Wrapper around pi-mono-ai for OpenClaw."""

    def __init__(
        self,
        provider: Provider = Provider.ANTHROPIC,
        model: str = "claude-sonnet-4-20250514",
        api_key: str | None = None,
        base_url: str | None = None,
        thinking_level: pi_ai.ThinkingLevel | None = None,
    ):
        """Initialize LLM wrapper.

        Args:
            provider: LLM provider to use
            model: Model identifier
            api_key: API key (defaults to env var)
            base_url: Custom base URL (for proxies/self-hosted)
            thinking_level: Thinking level for supported models
        """
        self._provider = provider
        self._model_name = model
        self._base_url = base_url
        self._thinking_level = thinking_level

        # Resolve API key
        if api_key:
            self._api_key = api_key
        else:
            self._api_key = pi_ai.get_env_api_key(provider.value)

        # Get the model
        if provider == Provider.OLLAMA and base_url:
            # Ollama requires special model config
            self._model = pi_ai.Model(
                id=model,
                name=model,
                api="openai-completions",
                provider=Provider.OLLAMA.value,
                base_url=base_url,
                reasoning="reasoning" in model.lower(),
            )
        else:
            self._model = pi_ai.get_model(provider.value, model)

    @property
    def model(self) -> pi_ai.Model:
        """Get the underlying pi-mono-ai model."""
        return self._model

    async def complete(
        self,
        messages: list[pi_ai.Message],
        system_prompt: str | None = None,
        tools: list[pi_ai.Tool] | None = None,
        max_tokens: int | None = None,
        temperature: float = 1.0,
        **kwargs,
    ) -> LLMResponse:
        """Send a completion request.

        Args:
            messages: Conversation messages
            system_prompt: System prompt
            tools: Available tools for tool calling
            max_tokens: Max tokens to generate
            temperature: Sampling temperature
            **kwargs: Additional provider-specific params

        Returns:
            LLMResponse with content and metadata
        """
        stream_options = pi_ai.StreamOptions(
            thinking=self._thinking_level,
        )

        result = await pi_ai.complete(
            model=self._model,
            messages=messages,
            system=system_prompt,
            tools=tools,
            max_tokens=max_tokens,
            temperature=temperature,
            stream_options=stream_options,
            **kwargs,
        )

        return LLMResponse(
            content=result.content or "",
            thinking=result.thinking,
            tool_calls=result.tool_calls,
            stop_reason=result.stop_reason,
            usage=result.usage,
        )

    async def stream(
        self,
        messages: list[pi_ai.Message],
        system_prompt: str | None = None,
        tools: list[pi_ai.Tool] | None = None,
        max_tokens: int | None = None,
        temperature: float = 1.0,
        **kwargs,
    ) -> AsyncGenerator[str, None]:
        """Stream completion response.

        Args:
            messages: Conversation messages
            system_prompt: System prompt
            tools: Available tools for tool calling
            max_tokens: Max tokens to generate
            temperature: Sampling temperature
            **kwargs: Additional provider-specific params

        Yields:
            Text deltas from the stream
        """
        stream_options = pi_ai.SimpleStreamOptions(
            thinking=self._thinking_level,
        )

        async for delta in pi_ai.stream_simple(
            model=self._model,
            messages=messages,
            system=system_prompt,
            tools=tools,
            max_tokens=max_tokens,
            temperature=temperature,
            stream_options=stream_options,
            **kwargs,
        ):
            yield delta


def get_model(provider: Provider, model: str, **kwargs) -> LLM:
    """Factory function to create an LLM instance.

    Args:
        provider: Provider enum value or string
        model: Model identifier
        **kwargs: Additional LLM init arguments

    Returns:
        Configured LLM instance
    """
    if isinstance(provider, str):
        provider = Provider(provider)
    return LLM(provider=provider, model=model, **kwargs)


# Module-level default instance
_default_llm: LLM | None = None


def set_default_llm(llm: LLM) -> None:
    """Set the default LLM instance."""
    global _default_llm
    _default_llm = llm


def get_default_llm() -> LLM | None:
    """Get the default LLM instance."""
    return _default_llm
