"""Tests for TUI module."""

from datetime import datetime
from unittest.mock import MagicMock, patch

import pytest

from openclaw.tui import (
    TUIApp,
    TUIConfig,
    ChatMessage,
    ChatMessageWidget,
    ChannelListWidget,
    ChatInputWidget,
    ChatHistoryWidget,
    HeaderWidget,
)


class TestChatMessage:
    """Test ChatMessage dataclass."""

    def test_chat_message_creation(self):
        """Test creating a ChatMessage."""
        msg = ChatMessage(
            id="msg1",
            content="Hello",
            sender="Alice",
            timestamp=datetime(2024, 1, 1, 12, 0, 0),
            is_user=True,
        )
        assert msg.id == "msg1"
        assert msg.content == "Hello"
        assert msg.sender == "Alice"
        assert msg.is_user is True

    def test_chat_message_defaults(self):
        """Test ChatMessage default values."""
        msg = ChatMessage(
            id="msg1",
            content="Hello",
            sender="Bob",
            timestamp=datetime.utcnow(),
        )
        assert msg.is_user is False


class TestChatMessageWidget:
    """Test ChatMessageWidget."""

    def test_widget_creation(self):
        """Test creating a ChatMessageWidget."""
        msg = ChatMessage(
            id="msg1",
            content="Test message",
            sender="User",
            timestamp=datetime(2024, 1, 1, 12, 0, 0),
            is_user=True,
        )
        widget = ChatMessageWidget(msg)
        assert widget.message == msg
        assert widget.padding_x == 1
        assert widget.padding_y == 0

    def test_widget_render(self):
        """Test rendering a ChatMessageWidget."""
        msg = ChatMessage(
            id="msg1",
            content="Test",
            sender="User",
            timestamp=datetime(2024, 1, 1, 12, 0, 0),
            is_user=True,
        )
        widget = ChatMessageWidget(msg)
        lines = widget.render(80)
        assert isinstance(lines, list)
        assert len(lines) > 0
        # Check that You and Test appear in the rendered output
        rendered = "\n".join(lines)
        assert "You" in rendered  # is_user=True shows "You"
        assert "Test" in rendered
    def test_widget_render_other_sender(self):
        """Test rendering a message from another sender."""
        msg = ChatMessage(
            id="msg1",
            content="Hello",
            sender="Alice",
            timestamp=datetime(2024, 1, 1, 12, 0, 0),
            is_user=False,
        )
        widget = ChatMessageWidget(msg)
        lines = widget.render(80)
        assert "Alice" in lines[0]

    def test_update_message(self):
        """Test updating the message."""
        msg1 = ChatMessage(
            id="msg1",
            content="Original",
            sender="User",
            timestamp=datetime.utcnow(),
        )
        widget = ChatMessageWidget(msg1)

        msg2 = ChatMessage(
            id="msg2",
            content="Updated",
            sender="User",
            timestamp=datetime.utcnow(),
        )
        widget.update_message(msg2)
        assert widget.message == msg2


class TestChannelListWidget:
    """Test ChannelListWidget."""

    def test_widget_creation(self):
        """Test creating a ChannelListWidget."""
        channels = ["general", "random", "dev"]
        widget = ChannelListWidget(channels)
        assert widget.channels == channels
        assert widget.selected_index == 0

    def test_select_next(self):
        """Test selecting next channel."""
        channels = ["general", "random", "dev"]
        widget = ChannelListWidget(channels)
        widget.select_next()
        assert widget.selected_index == 1
        widget.select_next()
        assert widget.selected_index == 2
        # Should not go beyond last
        widget.select_next()
        assert widget.selected_index == 2

    def test_select_previous(self):
        """Test selecting previous channel."""
        channels = ["general", "random", "dev"]
        widget = ChannelListWidget(channels)
        widget.select_next()
        widget.select_next()
        assert widget.selected_index == 2
        widget.select_previous()
        assert widget.selected_index == 1
        # Should not go below 0
        widget.select_previous()
        widget.select_previous()
        widget.select_previous()
        assert widget.selected_index == 0

    def test_get_selected(self):
        """Test getting selected channel."""
        channels = ["general", "random"]
        widget = ChannelListWidget(channels)
        assert widget.get_selected() == "general"
        widget.select_next()
        assert widget.get_selected() == "random"

    def test_get_selected_empty(self):
        """Test getting selected when no channels."""
        widget = ChannelListWidget([])
        assert widget.get_selected() is None

    def test_update_channels(self):
        """Test updating channel list."""
        widget = ChannelListWidget(["old1", "old2"])
        new_channels = ["new1", "new2", "new3"]
        widget.update_channels(new_channels)
        assert widget.channels == new_channels

    def test_on_select_callback(self):
        """Test on_select callback."""
        callback = MagicMock()
        channels = ["general", "random"]
        widget = ChannelListWidget(channels, on_select=callback)
        # Simulate enter key
        widget.handle_input("\r")  # Enter key
        callback.assert_called_once_with("general")


class TestChatInputWidget:
    """Test ChatInputWidget."""

    def test_widget_creation(self):
        """Test creating a ChatInputWidget."""
        widget = ChatInputWidget()
        assert widget.get_value() == ""

    def test_set_and_get_value(self):
        """Test setting and getting input value."""
        widget = ChatInputWidget()
        widget.set_value("hello")
        assert widget.get_value() == "hello"

    def test_clear(self):
        """Test clearing input."""
        widget = ChatInputWidget()
        widget.set_value("test")
        widget.clear()
        assert widget.get_value() == ""

    def test_on_submit_callback(self):
        """Test on_submit callback."""
        callback = MagicMock()
        widget = ChatInputWidget(on_submit=callback)
        # Simulate input and submit
        widget.set_value("hello")
        widget._handle_submit("hello")
        callback.assert_called_once_with("hello")
        # Input should be cleared after submit
        assert widget.get_value() == ""

    def test_on_escape_callback(self):
        """Test on_escape callback."""
        callback = MagicMock()
        widget = ChatInputWidget(on_escape=callback)
        widget._handle_escape()
        callback.assert_called_once()


class TestChatHistoryWidget:
    """Test ChatHistoryWidget."""

    def test_widget_creation(self):
        """Test creating a ChatHistoryWidget."""
        widget = ChatHistoryWidget()
        assert widget.messages == []
        assert widget.max_messages == 100

    def test_add_message(self):
        """Test adding a message."""
        widget = ChatHistoryWidget()
        msg = ChatMessage(
            id="msg1",
            content="Hello",
            sender="User",
            timestamp=datetime.utcnow(),
        )
        widget.add_message(msg)
        assert len(widget.messages) == 1
        assert widget.messages[0] == msg

    def test_clear_messages(self):
        """Test clearing all messages."""
        widget = ChatHistoryWidget()
        msg = ChatMessage(
            id="msg1",
            content="Hello",
            sender="User",
            timestamp=datetime.utcnow(),
        )
        widget.add_message(msg)
        widget.clear_messages()
        assert widget.messages == []

    def test_max_messages_limit(self):
        """Test that messages are trimmed to max."""
        widget = ChatHistoryWidget(max_messages=3)
        for i in range(5):
            msg = ChatMessage(
                id=f"msg{i}",
                content=f"Message {i}",
                sender="User",
                timestamp=datetime.utcnow(),
            )
            widget.add_message(msg)
        assert len(widget.messages) == 3
        # Should keep the most recent
        assert widget.messages[0].id == "msg2"


class TestHeaderWidget:
    """Test HeaderWidget."""

    def test_widget_creation(self):
        """Test creating a HeaderWidget."""
        widget = HeaderWidget()
        assert widget.title == "OpenClaw"
        assert widget.status == "●"
        assert widget.current_channel is None

    def test_custom_values(self):
        """Test creating with custom values."""
        widget = HeaderWidget(
            title="TestApp",
            status="○",
            current_channel="general",
        )
        assert widget.title == "TestApp"
        assert widget.status == "○"
        assert widget.current_channel == "general"

    def test_set_status(self):
        """Test setting status."""
        widget = HeaderWidget()
        widget.set_status("⚡")
        assert widget.status == "⚡"

    def test_set_channel(self):
        """Test setting channel."""
        widget = HeaderWidget()
        widget.set_channel("random")
        assert widget.current_channel == "random"

    def test_render(self):
        """Test rendering header."""
        widget = HeaderWidget(
            title="Test",
            status="●",
            current_channel="general",
        )
        lines = widget.render(80)
        assert isinstance(lines, list)
        assert len(lines) > 0
        content = lines[0]
        assert "Test" in content
        assert "general" in content


class TestTUIApp:
    """Test TUIApp."""

    @patch("openclaw.tui.ProcessTerminal")
    @patch("openclaw.tui.TUI")
    def test_app_creation(self, mock_tui_class, mock_terminal_class):
        """Test creating a TUIApp."""
        mock_terminal = MagicMock()
        mock_tui = MagicMock()
        mock_terminal_class.return_value = mock_terminal
        mock_tui_class.return_value = mock_tui

        config = TUIConfig(title="Test App")
        channels = ["general", "random"]
        app = TUIApp(config=config, channels=channels)

        assert app.config == config
        assert app.channels == channels
        assert app._current_channel is None

    @patch("openclaw.tui.ProcessTerminal")
    @patch("openclaw.tui.TUI")
    def test_add_message(self, mock_tui_class, mock_terminal_class):
        """Test adding a message to the app."""
        mock_terminal = MagicMock()
        mock_tui = MagicMock()
        mock_terminal_class.return_value = mock_terminal
        mock_tui_class.return_value = mock_tui

        app = TUIApp()
        app.add_message("Hello", sender="Test")
        # Should not raise

    @patch("openclaw.tui.ProcessTerminal")
    @patch("openclaw.tui.TUI")
    def test_update_channels(self, mock_tui_class, mock_terminal_class):
        """Test updating channels."""
        mock_terminal = MagicMock()
        mock_tui = MagicMock()
        mock_terminal_class.return_value = mock_terminal
        mock_tui_class.return_value = mock_tui

        app = TUIApp()
        new_channels = ["channel1", "channel2"]
        app.update_channels(new_channels)
        assert app.channels == new_channels

    @patch("openclaw.tui.ProcessTerminal")
    @patch("openclaw.tui.TUI")
    def test_set_status(self, mock_tui_class, mock_terminal_class):
        """Test setting status."""
        mock_terminal = MagicMock()
        mock_tui = MagicMock()
        mock_terminal_class.return_value = mock_terminal
        mock_tui_class.return_value = mock_tui

        app = TUIApp()
        app.set_status("○")
        # Should not raise

    @patch("openclaw.tui.ProcessTerminal")
    @patch("openclaw.tui.TUI")
    def test_get_current_channel(self, mock_tui_class, mock_terminal_class):
        """Test getting current channel."""
        mock_terminal = MagicMock()
        mock_tui = MagicMock()
        mock_terminal_class.return_value = mock_terminal
        mock_tui_class.return_value = mock_tui

        app = TUIApp(channels=["general"])
        assert app.get_current_channel() is None

    @patch("openclaw.tui.ProcessTerminal")
    @patch("openclaw.tui.TUI")
    def test_on_message_callback(self, mock_tui_class, mock_terminal_class):
        """Test on_message callback."""
        mock_terminal = MagicMock()
        mock_tui = MagicMock()
        mock_terminal_class.return_value = mock_terminal
        mock_tui_class.return_value = mock_tui

        callback = MagicMock()
        app = TUIApp(on_message=callback)
        app._on_input_submit("test message")
        callback.assert_called_once_with("test message")

    @patch("openclaw.tui.ProcessTerminal")
    @patch("openclaw.tui.TUI")
    def test_on_channel_switch_callback(self, mock_tui_class, mock_terminal_class):
        """Test on_channel_switch callback."""
        mock_terminal = MagicMock()
        mock_tui = MagicMock()
        mock_terminal_class.return_value = mock_terminal
        mock_tui_class.return_value = mock_tui

        callback = MagicMock()
        app = TUIApp(channels=["general"], on_channel_switch=callback)
        app._on_channel_selected("general")
        callback.assert_called_once_with("general")

    @patch("openclaw.tui.ProcessTerminal")
    @patch("openclaw.tui.TUI")
    def test_start_stop(self, mock_tui_class, mock_terminal_class):
        """Test starting and stopping the app."""
        mock_terminal = MagicMock()
        mock_tui = MagicMock()
        mock_terminal_class.return_value = mock_terminal
        mock_tui_class.return_value = mock_tui

        app = TUIApp()
        assert not app.is_running()

        app.start()
        assert app.is_running()
        mock_tui.start.assert_called_once()

        app.stop()
        assert not app.is_running()
        mock_tui.stop.assert_called_once()

    @patch("openclaw.tui.ProcessTerminal")
    @patch("openclaw.tui.TUI")
    def test_handle_global_input_quit(self, mock_tui_class, mock_terminal_class):
        """Test global quit shortcut."""
        mock_terminal = MagicMock()
        mock_tui = MagicMock()
        mock_terminal_class.return_value = mock_terminal
        mock_tui_class.return_value = mock_tui

        app = TUIApp()
        app.start()

        # Ctrl+Q should stop the app
        result = app._handle_global_input("\x11")  # Ctrl+Q
        assert result == {"consume": True}

    @patch("openclaw.tui.ProcessTerminal")
    @patch("openclaw.tui.TUI")
    def test_handle_global_input_unhandled(self, mock_tui_class, mock_terminal_class):
        """Test non-shortcut input is passed to focused widget."""
        mock_terminal = MagicMock()
        mock_tui = MagicMock()
        mock_tui_class.return_value = mock_terminal
        mock_tui_class.return_value = mock_tui

        app = TUIApp()
        # Non-shortcut input should be passed to focused widget
        # Returns None to let TUI handle rendering
        result = app._handle_global_input("a")  # Regular character
        assert result is None
