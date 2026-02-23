"""Plugin system using entry points."""

from __future__ import annotations

import importlib.metadata
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any

from openclaw.infra.errors import RuntimeError


class PluginError(RuntimeError):
    """Plugin-related error."""

    def __init__(self, message: str = "Plugin error") -> None:
        super().__init__(message)


class Plugin(ABC):
    """Abstract base class for plugins."""

    name: str = ""
    version: str = ""

    @abstractmethod
    def on_load(self) -> None:
        """Called when plugin is loaded."""
        pass

    @abstractmethod
    def on_unload(self) -> None:
        """Called when plugin is unloaded."""
        pass

    def get_tools(self) -> list[dict[str, Any]]:
        """Return list of tools provided by this plugin."""
        return []


@dataclass
class PluginInfo:
    """Information about a loaded plugin."""

    name: str
    version: str
    instance: Plugin | None = None
    enabled: bool = True
    metadata: dict[str, Any] = field(default_factory=dict)


class PluginManager:
    """Manager for loading and managing plugins."""

    ENTRY_POINT_GROUP = "openclaw.plugins"

    def __init__(self) -> None:
        self._plugins: dict[str, PluginInfo] = {}
        self._discovered: dict[str, type[Plugin]] = {}

    def discover_plugins(self) -> list[str]:
        """Discover available plugins via entry points."""
        discovered = []
        try:
            eps = importlib.metadata.entry_points()
            if hasattr(eps, "select"):
                # Python 3.10+ API
                plugin_eps = eps.select(group=self.ENTRY_POINT_GROUP)
            else:
                # Legacy API
                plugin_eps = eps.get(self.ENTRY_POINT_GROUP, [])

            for ep in plugin_eps:
                try:
                    plugin_class = ep.load()
                    if issubclass(plugin_class, Plugin):
                        self._discovered[ep.name] = plugin_class
                        discovered.append(ep.name)
                except Exception:
                    continue
        except Exception:
            pass
        return discovered

    def load_plugin(self, name: str) -> PluginInfo:
        """Load a plugin by name."""
        if name in self._plugins:
            return self._plugins[name]

        if name not in self._discovered:
            raise PluginError(f"Plugin {name} not discovered")

        plugin_class = self._discovered[name]
        try:
            instance = plugin_class()
            instance.on_load()

            info = PluginInfo(
                name=getattr(instance, "name", name),
                version=getattr(instance, "version", "unknown"),
                instance=instance,
                enabled=True,
            )
            self._plugins[name] = info
            return info
        except Exception as e:
            raise PluginError(f"Failed to load plugin {name}: {e}")

    def unload_plugin(self, name: str) -> None:
        """Unload a plugin."""
        info = self._plugins.get(name)
        if not info:
            raise PluginError(f"Plugin {name} not loaded")

        if info.instance:
            try:
                info.instance.on_unload()
            except Exception:
                pass

        del self._plugins[name]

    def list_plugins(self) -> list[PluginInfo]:
        """List all loaded plugins."""
        return list(self._plugins.values())

    def list_discovered(self) -> list[str]:
        """List all discovered plugin names."""
        return list(self._discovered.keys())

    def get_plugin(self, name: str) -> PluginInfo | None:
        """Get loaded plugin info by name."""
        return self._plugins.get(name)

    def is_loaded(self, name: str) -> bool:
        """Check if a plugin is loaded."""
        return name in self._plugins

    def enable_plugin(self, name: str) -> None:
        """Enable a plugin."""
        info = self._plugins.get(name)
        if not info:
            raise PluginError(f"Plugin {name} not loaded")
        info.enabled = True

    def disable_plugin(self, name: str) -> None:
        """Disable a plugin."""
        info = self._plugins.get(name)
        if not info:
            raise PluginError(f"Plugin {name} not loaded")
        info.enabled = False

    def get_all_tools(self) -> list[dict[str, Any]]:
        """Get all tools from all enabled plugins."""
        tools = []
        for info in self._plugins.values():
            if info.enabled and info.instance:
                tools.extend(info.instance.get_tools())
        return tools

    @property
    def plugin_count(self) -> int:
        """Number of loaded plugins."""
        return len(self._plugins)
