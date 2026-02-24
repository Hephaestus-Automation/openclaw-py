"""Configuration schema definitions using Pydantic."""

from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field, field_validator


class GatewayConfig(BaseModel):
    """Gateway server configuration."""

    host: str = Field(default="localhost", description="Gateway host address")
    port: int = Field(default=8765, ge=1, le=65535, description="Gateway port")
    websocket_path: str = Field(default="/ws", description="WebSocket path")

    @field_validator("port")
    @classmethod
    def validate_port(cls, v: int) -> int:
        if not 1 <= v <= 65535:
            raise ValueError("Port must be between 1 and 65535")
        return v


class AgentsConfig(BaseModel):
    """Agent configuration."""

    default_model: str = Field(default="claude-3-sonnet-20240229", description="Default LLM model")
    provider: str = Field(default="openai", description="Model provider: openai, zhipu, anthropic")
    max_tokens: int = Field(default=4096, ge=1, description="Maximum tokens per response")
    temperature: float = Field(default=0.7, ge=0.0, le=2.0, description="Response temperature")
    api_key_env: str = Field(default="OPENAI_API_KEY", description="Environment variable name for API key")


class ChannelsConfig(BaseModel):
    """Channel configuration."""

    enabled: list[str] = Field(default_factory=list, description="List of enabled channels")
    telegram_token: str | None = Field(default=None, description="Telegram bot token")
    discord_token: str | None = Field(default=None, description="Discord bot token")
    slack_token: str | None = Field(default=None, description="Slack bot token")


class LoggingConfig(BaseModel):
    """Logging configuration."""

    level: str = Field(default="INFO", description="Log level")
    format: str = Field(default="console", description="Log format (console or json)")
    file: Path | None = Field(default=None, description="Log file path")

    @field_validator("level")
    @classmethod
    def validate_level(cls, v: str) -> str:
        valid_levels = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}
        v_upper = v.upper()
        if v_upper not in valid_levels:
            raise ValueError(f"Log level must be one of {valid_levels}")
        return v_upper

    @field_validator("format")
    @classmethod
    def validate_format(cls, v: str) -> str:
        valid_formats = {"console", "json"}
        if v not in valid_formats:
            raise ValueError(f"Format must be one of {valid_formats}")
        return v


class Config(BaseModel):
    """Main configuration model."""

    gateway: GatewayConfig = Field(default_factory=GatewayConfig)
    agents: AgentsConfig = Field(default_factory=AgentsConfig)
    channels: ChannelsConfig = Field(default_factory=ChannelsConfig)
    logging: LoggingConfig = Field(default_factory=LoggingConfig)

    model_config = {"extra": "forbid"}
