"""Configuration file loader."""

from pathlib import Path
from typing import Any

import yaml

from openclaw.config.schema import Config
from openclaw.infra.constants import DEFAULT_CONFIG_PATH
from openclaw.infra.errors import ConfigError


def load_config(config_path: str | Path | None = None) -> Config:
    """Load configuration from YAML file.

    Args:
        config_path: Path to config file. If None, uses default path.

    Returns:
        Config object.

    Raises:
        ConfigError: If configuration is invalid.
    """
    path = Path(config_path) if config_path else Path(DEFAULT_CONFIG_PATH).expanduser()

    if not path.exists():
        return Config()

    try:
        content = path.read_text()
        data = yaml.safe_load(content) or {}
        return Config(**data)
    except yaml.YAMLError as e:
        raise ConfigError(f"Failed to parse config file: {e}") from e
    except Exception as e:
        raise ConfigError(f"Failed to load config: {e}") from e


def save_config(config: Config, config_path: str | Path | None = None) -> None:
    """Save configuration to YAML file.

    Args:
        config: Config object to save.
        config_path: Path to config file. If None, uses default path.

    Raises:
        ConfigError: If saving fails.
    """
    path = Path(config_path) if config_path else Path(DEFAULT_CONFIG_PATH).expanduser()

    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        content = yaml.dump(config.model_dump(mode="python"), default_flow_style=False)
        path.write_text(content)
    except Exception as e:
        raise ConfigError(f"Failed to save config: {e}") from e
