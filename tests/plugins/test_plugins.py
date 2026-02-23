"""Tests for plugin system."""

import pytest
from unittest.mock import MagicMock, patch

from openclaw.plugins import Plugin, PluginError, PluginInfo, PluginManager


class MockPlugin(Plugin):
    name = "mock-plugin"
    version = "1.0.0"

    def __init__(self) -> None:
        self.loaded = False
        self.unloaded = False

    def on_load(self) -> None:
        self.loaded = True

    def on_unload(self) -> None:
        self.unloaded = True

    def get_tools(self) -> list[dict]:
        return [{"name": "mock_tool"}]


class TestPluginManager:
    def test_init(self) -> None:
        manager = PluginManager()
        assert manager.plugin_count == 0

    def test_discover_plugins(self) -> None:
        manager = PluginManager()

        mock_ep = MagicMock()
        mock_ep.name = "test-plugin"
        mock_ep.load = MagicMock(return_value=MockPlugin)

        with patch("importlib.metadata.entry_points") as mock_eps:
            mock_eps.return_value.select = MagicMock(return_value=[mock_ep])
            discovered = manager.discover_plugins()

        assert "test-plugin" in discovered

    def test_load_plugin(self) -> None:
        manager = PluginManager()
        manager._discovered["test"] = MockPlugin

        info = manager.load_plugin("test")
        assert info.name == "mock-plugin"
        assert info.instance is not None
        assert info.instance.loaded is True
        assert manager.plugin_count == 1

    def test_load_nonexistent_plugin_raises(self) -> None:
        manager = PluginManager()
        with pytest.raises(PluginError, match="not discovered"):
            manager.load_plugin("nonexistent")

    def test_unload_plugin(self) -> None:
        manager = PluginManager()
        manager._discovered["test"] = MockPlugin

        manager.load_plugin("test")
        plugin = manager._plugins["test"].instance
        manager.unload_plugin("test")

        assert plugin.unloaded is True
        assert manager.plugin_count == 0

    def test_unload_nonexistent_plugin_raises(self) -> None:
        manager = PluginManager()
        with pytest.raises(PluginError, match="not loaded"):
            manager.unload_plugin("nonexistent")

    def test_list_plugins(self) -> None:
        manager = PluginManager()
        manager._discovered["test"] = MockPlugin

        manager.load_plugin("test")
        plugins = manager.list_plugins()

        assert len(plugins) == 1
        assert plugins[0].name == "mock-plugin"

    def test_get_plugin(self) -> None:
        manager = PluginManager()
        manager._discovered["test"] = MockPlugin

        manager.load_plugin("test")
        info = manager.get_plugin("test")

        assert info is not None
        assert info.name == "mock-plugin"

    def test_get_nonexistent_plugin(self) -> None:
        manager = PluginManager()
        info = manager.get_plugin("nonexistent")
        assert info is None

    def test_is_loaded(self) -> None:
        manager = PluginManager()
        manager._discovered["test"] = MockPlugin

        assert not manager.is_loaded("test")
        manager.load_plugin("test")
        assert manager.is_loaded("test")

    def test_enable_disable_plugin(self) -> None:
        manager = PluginManager()
        manager._discovered["test"] = MockPlugin

        manager.load_plugin("test")
        manager.disable_plugin("test")
        assert manager._plugins["test"].enabled is False

        manager.enable_plugin("test")
        assert manager._plugins["test"].enabled is True

    def test_get_all_tools(self) -> None:
        manager = PluginManager()
        manager._discovered["test"] = MockPlugin

        manager.load_plugin("test")
        tools = manager.get_all_tools()

        assert len(tools) == 1
        assert tools[0]["name"] == "mock_tool"

    def test_get_all_tools_excludes_disabled(self) -> None:
        manager = PluginManager()
        manager._discovered["test"] = MockPlugin

        manager.load_plugin("test")
        manager.disable_plugin("test")
        tools = manager.get_all_tools()

        assert len(tools) == 0
