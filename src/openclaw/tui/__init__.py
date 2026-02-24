"""Terminal UI module for OpenClaw using pi-mono-tui."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Callable

from pi_tui import Key, TUI, matches_key
from pi_tui.components import Box, Spacer
from pi_tui.terminal import ProcessTerminal

from openclaw.tui.widgets import (
    ChannelListWidget,
    ChatHistoryWidget,
    ChatInputWidget,
    ChatMessage,
    ChatMessageWidget,
    HeaderWidget,
)


@dataclass
class TUIConfig:
    """Configuration for TUIApp."""

    title: str = "OpenClaw"
    max_messages: int = 100
    show_timestamps: bool = True


class TUIApp:
    """Terminal UI application for OpenClaw.

    Layout:
        - Header (status/channel)
        - Main area (sidebar + chat)
        - Input box
    """

    def __init__(
        self,
        config: TUIConfig | None = None,
        channels: list[str] | None = None,
        on_message: Callable[[str], None] | None = None,
        on_channel_switch: Callable[[str], None] | None = None,
    ) -> None:
        """Initialize the TUI application.

        Args:
            config: TUI configuration
            channels: List of available channel names
            on_message: Callback when user submits a message
            on_channel_switch: Callback when user switches channel
        """
        self.config = config or TUIConfig()
        self.channels = channels or []
        self.on_message = on_message
        self.on_channel_switch = on_channel_switch

        # Terminal and TUI - enable hardware cursor for input
        self._terminal = ProcessTerminal()
        self._tui = TUI(self._terminal, show_hardware_cursor=True)

        # State
        self._current_channel: str | None = None
        self._is_running = False

        # Widgets
        self._header: HeaderWidget | None = None
        self._channel_list: ChannelListWidget | None = None
        self._chat_history: ChatHistoryWidget | None = None
        self._chat_input: ChatInputWidget | None = None
        self._main_container: Box | None = None
        self._sidebar_container: Box | None = None

        self._setup_ui()

    def _setup_ui(self) -> None:
        """Set up the UI components."""
        # Header
        self._header = HeaderWidget(
            title=self.config.title,
            status="●",
            current_channel=None,
        )
        self._tui.add_child(self._header)

        # Sidebar with channel list
        self._sidebar_container = Box(padding_x=0, padding_y=0)
        self._channel_list = ChannelListWidget(
            channels=self.channels,
            on_select=self._on_channel_selected,
            max_visible=15,
        )
        self._sidebar_container.add_child(self._channel_list)

        # Chat history
        self._chat_history = ChatHistoryWidget(
            max_messages=self.config.max_messages,
        )

        # Main content area (sidebar + chat)
        self._main_container = Box(padding_x=0, padding_y=0)
        self._main_container.add_child(self._sidebar_container)
        self._main_container.add_child(self._chat_history)
        self._tui.add_child(self._main_container)

        # Input area
        self._chat_input = ChatInputWidget(
            on_submit=self._on_input_submit,
            on_escape=self._on_input_escape,
            prompt="> ",
        )
        self._tui.add_child(self._chat_input)

        # Add spacer to fill remaining space
        self._tui.add_child(Spacer())

        # Set focus to input widget - this is crucial for input to work!
        self._tui.set_focus(self._chat_input)

        # Set up global key handlers for shortcuts only
        self._tui.add_input_listener(self._handle_global_input)

    def _force_render(self) -> None:
        """Force a full re-render after input."""
        # Force full render by clearing previous lines
        # Note: pi-mono-tui 0.1.2+ now resets _render_requested in _do_render
        self._tui._previous_lines = []
        self._tui.request_render()

    def _handle_global_input(self, data: str) -> dict | None:
        """Handle global keyboard shortcuts.

        Only intercepts Ctrl+Q/C to quit and Ctrl+N/P for channel navigation.
        All other input passes through to the focused widget.

        Args:
            data: Input data from terminal

        Returns:
            Dict if input was handled, None to pass through to focused widget
        """
        # Ctrl+Q - Quit
        if matches_key(data, Key.ctrl("q")):
            self.stop()
            return {"consume": True}

        # Ctrl+C - Quit
        if matches_key(data, Key.ctrl("c")):
            self.stop()
            return {"consume": True}

        # Ctrl+N - Next channel
        if matches_key(data, Key.ctrl("n")):
            if self._channel_list:
                self._channel_list.select_next()
                selected = self._channel_list.get_selected()
                if selected:
                    self._on_channel_selected(selected)
            return {"consume": True}

        # Ctrl+P - Previous channel
        if matches_key(data, Key.ctrl("p")):
            if self._channel_list:
                self._channel_list.select_previous()
                selected = self._channel_list.get_selected()
                if selected:
                    self._on_channel_selected(selected)
            return {"consume": True}

        # Pass through to focused widget - TUI will handle calling handle_input and request_render
        return None

    def _on_channel_selected(self, channel: str) -> None:
        """Handle channel selection.

        Args:
            channel: The selected channel name
        """
        self._current_channel = channel
        if self._header:
            self._header.set_channel(channel)
        if self._chat_history:
            self._chat_history.clear_messages()
        if self.on_channel_switch:
            self.on_channel_switch(channel)

    def _on_input_submit(self, text: str) -> None:
        """Handle input submission.

        Args:
            text: The submitted text
        """
        if not text.strip():
            return

        # Add user message to history
        if self._chat_history:
            message = ChatMessage(
                id=f"user_{datetime.utcnow().timestamp()}",
                content=text,
                sender="You",
                timestamp=datetime.utcnow(),
                is_user=True,
            )
            self._chat_history.add_message(message)

        # Call user callback
        if self.on_message:
            self.on_message(text)

    def _on_input_escape(self) -> None:
        """Handle escape key in input."""
        # Clear input
        if self._chat_input:
            self._chat_input.clear()

    def add_message(
        self,
        content: str,
        sender: str = "Assistant",
        message_id: str | None = None,
    ) -> None:
        """Add a message to the chat history.

        Args:
            content: Message content
            sender: Message sender name
            message_id: Optional message ID
        """
        if self._chat_history is None:
            return

        message = ChatMessage(
            id=message_id or f"msg_{datetime.utcnow().timestamp()}",
            content=content,
            sender=sender,
            timestamp=datetime.utcnow(),
            is_user=False,
        )
        self._chat_history.add_message(message)

    def clear_messages(self) -> None:
        """Clear all messages from chat history."""
        if self._chat_history:
            self._chat_history.clear_messages()

    def update_channels(self, channels: list[str]) -> None:
        """Update the channel list.

        Args:
            channels: New list of channel names
        """
        self.channels = channels
        if self._channel_list:
            self._channel_list.update_channels(channels)

    def set_status(self, status: str) -> None:
        """Set the status indicator.

        Args:
            status: The status string (e.g., "●", "○", "⚡")
        """
        if self._header:
            self._header.set_status(status)

    def get_current_channel(self) -> str | None:
        """Get the currently selected channel.

        Returns:
            The current channel name or None
        """
        return self._current_channel

    def start(self) -> None:
        """Start the TUI application."""
        self._is_running = True
        self._tui.start()

    def stop(self) -> None:
        """Stop the TUI application."""
        self._is_running = False
        self._tui.stop()

    def is_running(self) -> bool:
        """Check if the TUI is running.

        Returns:
            True if running, False otherwise
        """
        return self._is_running


__all__ = [
    "TUIApp",
    "TUIConfig",
    "ChatMessage",
    "ChatMessageWidget",
    "ChannelListWidget",
    "ChatInputWidget",
    "ChatHistoryWidget",
    "HeaderWidget",
]
