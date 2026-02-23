"""Tests for config/loader.py."""

import tempfile
from pathlib import Path

import pytest
import yaml

from openclaw.config.loader import load_config, save_config
from openclaw.config.schema import Config
from openclaw.infra.errors import ConfigError


class TestLoadConfig:
    def test_load_empty_file(self, tmp_path: Path):
        config_file = tmp_path / "config.yaml"
        config_file.write_text("")
        cfg = load_config(config_file)
        assert isinstance(cfg, Config)

    def test_load_valid_config(self, tmp_path: Path):
        config_file = tmp_path / "config.yaml"
        config_data = {"gateway": {"host": "0.0.0.0", "port": 9000}}
        config_file.write_text(yaml.dump(config_data))
        cfg = load_config(config_file)
        assert cfg.gateway.host == "0.0.0.0"
        assert cfg.gateway.port == 9000

    def test_load_nonexistent_file(self):
        cfg = load_config("/nonexistent/path/config.yaml")
        assert isinstance(cfg, Config)

    def test_load_invalid_yaml(self, tmp_path: Path):
        config_file = tmp_path / "config.yaml"
        config_file.write_text("invalid: [yaml: content")
        with pytest.raises(ConfigError):
            load_config(config_file)

    def test_load_invalid_config_values(self, tmp_path: Path):
        config_file = tmp_path / "config.yaml"
        config_file.write_text("gateway:\n  port: 99999")
        with pytest.raises(ConfigError):
            load_config(config_file)


class TestSaveConfig:
    def test_save_config(self, tmp_path: Path):
        config_file = tmp_path / "config.yaml"
        cfg = Config(gateway={"host": "testhost", "port": 8080})
        save_config(cfg, config_file)
        assert config_file.exists()
        loaded = load_config(config_file)
        assert loaded.gateway.host == "testhost"
        assert loaded.gateway.port == 8080

    def test_save_creates_directory(self, tmp_path: Path):
        config_file = tmp_path / "subdir" / "config.yaml"
        cfg = Config()
        save_config(cfg, config_file)
        assert config_file.exists()
