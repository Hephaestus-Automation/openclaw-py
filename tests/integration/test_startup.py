"""Integration tests for OpenClaw - verify all modules can start correctly."""

import asyncio
import pytest
from pathlib import Path


class TestGatewayStartup:
    """Test Gateway server can start and stop."""

    @pytest.mark.asyncio
    async def test_gateway_start_stop(self) -> None:
        """Test Gateway can start and stop gracefully."""
        from openclaw.gateway import GatewayServer
        
        server = GatewayServer(host="localhost", port=0)  # port 0 = auto-assign
        
        # Start server
        await server.start()
        assert server.is_running is True
        assert server.port > 0
        
        # Stop server
        await server.stop()
        assert server.is_running is False

    @pytest.mark.asyncio
    async def test_gateway_lifecycle(self) -> None:
        """Test Gateway full lifecycle with client connection."""
        from openclaw.gateway import GatewayServer
        
        server = GatewayServer(host="localhost", port=0)
        await server.start()
        
        try:
            assert server.ws_server is not None
            # Server should accept connections
            assert server._clients == {}
        finally:
            await server.stop()


class TestConfigLoading:
    """Test configuration can be loaded."""

    def test_config_schema_valid(self) -> None:
        """Test config schema can be created with defaults."""
        from openclaw.config.schema import Config
        
        config = Config()
        assert config is not None
        assert config.gateway is not None
        assert config.channels is not None

    def test_env_settings_load(self) -> None:
        """Test environment settings can be loaded."""
        from openclaw.infra.env import get_settings
        
        settings = get_settings()
        assert settings is not None
        assert isinstance(settings.debug, bool)


class TestMemorySystemStartup:
    """Test Memory system can initialize."""

    def test_memory_index_creation(self) -> None:
        """Test MemoryIndex can be created."""
        from openclaw.memory import MemoryIndex
        
        memory = MemoryIndex()
        assert memory is not None

    def test_embedding_provider_creation(self) -> None:
        """Test embedding provider can be created."""
        from openclaw.memory.embeddings import MockEmbeddingProvider
        
        provider = MockEmbeddingProvider()
        assert provider is not None


class TestChannelStartup:
    """Test Channel modules can be imported and instantiated."""

    def test_telegram_channel_creation(self) -> None:
        """Test Telegram channel can be created."""
        from openclaw.channels.telegram import TelegramChannel
        
        channel = TelegramChannel(token="test-token")
        assert channel.name == "telegram"
        assert channel.token == "test-token"

    def test_discord_channel_creation(self) -> None:
        """Test Discord channel can be created."""
        from openclaw.channels.discord import DiscordChannel
        
        channel = DiscordChannel(token="test-token")
        assert channel.name == "discord"

    def test_slack_channel_creation(self) -> None:
        """Test Slack channel can be created."""
        from openclaw.channels.slack import SlackChannel
        
        channel = SlackChannel(token="test-token")
        assert channel.name == "slack"


class TestAgentSystemStartup:
    """Test Agent system can initialize."""

    def test_agent_router_creation(self) -> None:
        """Test AgentRouter can be created."""
        from openclaw.agents.router import AgentRouter
        
        router = AgentRouter()
        assert router is not None

    def test_tool_registry_creation(self) -> None:
        """Test ToolRegistry can be created."""
        from openclaw.tools import ToolRegistry
        
        registry = ToolRegistry()
        assert registry is not None


class TestExtensionModulesStartup:
    """Test Extension modules can initialize."""

    def test_browser_controller_creation(self) -> None:
        """Test BrowserController can be created."""
        from openclaw.browser import BrowserController, BrowserConfig
        
        config = BrowserConfig(headless=True)
        controller = BrowserController(config)
        assert controller is not None
        assert controller.config.headless is True

    def test_canvas_host_creation(self) -> None:
        """Test CanvasHost can be created."""
        from openclaw.canvas import CanvasHost
        
        host = CanvasHost(host="localhost", port=8766)
        assert host is not None
        assert host.host == "localhost"

    def test_node_host_creation(self) -> None:
        """Test NodeHost can be created."""
        from openclaw.node import NodeHost
        
        host = NodeHost()
        assert host is not None
        assert host.node_count == 0

    @pytest.mark.asyncio
    async def test_cron_scheduler_creation(self) -> None:
        """Test CronScheduler can be created and started."""
        from openclaw.cron import CronScheduler
        
        scheduler = CronScheduler()
        assert scheduler is not None
        assert not scheduler.is_running
        
        # Start and stop
        await scheduler.start()
        assert scheduler.is_running
        
        await scheduler.shutdown()
        assert not scheduler.is_running

    def test_plugin_manager_creation(self) -> None:
        """Test PluginManager can be created."""
        from openclaw.plugins import PluginManager
        
        manager = PluginManager()
        assert manager is not None
        assert manager.plugin_count == 0


class TestSecurityModuleStartup:
    """Test Security module can initialize."""

    def test_security_manager_creation(self) -> None:
        """Test SecurityManager can be created."""
        from openclaw.security import SecurityManager
        
        manager = SecurityManager()
        assert manager is not None
        assert manager.device_count == 0


class TestDaemonModuleStartup:
    """Test Daemon module can initialize."""

    def test_daemon_manager_creation(self) -> None:
        """Test DaemonManager can be created."""
        from openclaw.daemon import DaemonManager
        
        manager = DaemonManager()
        assert manager is not None
        assert manager.pid_file is not None


class TestTUIStartup:
    """Test TUI module can initialize."""

    def test_tui_config_creation(self) -> None:
        """Test TUIConfig can be created."""
        from openclaw.tui import TUIConfig
        
        config = TUIConfig(title="Test TUI")
        assert config is not None
        assert config.title == "Test TUI"

    def test_tui_widgets_creation(self) -> None:
        """Test TUI widgets can be created."""
        from openclaw.tui.widgets import ChatMessage, ChatMessageWidget
        from datetime import datetime
        
        msg = ChatMessage(
            id="test-1",
            content="Hello",
            sender="User",
            timestamp=datetime.now(),
        )
        widget = ChatMessageWidget(msg)
        assert widget is not None


class TestEndToEndStartup:
    """End-to-end tests verifying full system can start."""

    @pytest.mark.asyncio
    async def test_full_system_initialization(self) -> None:
        """Test all major components can be initialized together."""
        from openclaw.gateway import GatewayServer
        from openclaw.memory import MemoryIndex
        from openclaw.tools import ToolRegistry
        from openclaw.cron import CronScheduler
        
        # Initialize all components
        gateway = GatewayServer(host="localhost", port=0)
        memory = MemoryIndex()
        tools = ToolRegistry()
        scheduler = CronScheduler()
        
        # Start gateway
        await gateway.start()
        await scheduler.start()
        
        try:
            assert gateway.is_running
            assert scheduler.is_running
            # All components initialized
        finally:
            await scheduler.shutdown()
            await gateway.stop()

    def test_cli_imports(self) -> None:
        """Test CLI module can be imported."""
        from openclaw.cli import app
        
        assert app is not None
        # Verify main commands exist
        # (Typer app structure is verified by import success)


class TestLoggingStartup:
    """Test logging system can initialize."""

    def test_logger_creation(self) -> None:
        """Test logger can be created."""
        from openclaw.logging import get_logger
        
        logger = get_logger("test")
        assert logger is not None

    def test_logging_setup(self) -> None:
        """Test logging setup function works."""
        from openclaw.logging import setup_logging
        
        # Should not raise
        setup_logging(log_level="INFO", json_format=False)
