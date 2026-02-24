"""TUI widgets for OpenClaw chat interface."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Callable

from pi_tui import Component, Key, matches_key
from pi_tui.components import Box, Input, SelectItem, SelectList, Text


@dataclass
class ChatMessage:
    """A chat message data class."""

    id: str
    content: str
    sender: str
    timestamp: datetime
    is_user: bool = False


class ChatMessageWidget(Component):
    """Widget for rendering a single chat message."""

    def __init__(
        self,
        message: ChatMessage,
        padding_x: int = 1,
        padding_y: int = 0,
    ) -> None:
        """Initialize the chat message widget.

        Args:
            message: The chat message to display
            padding_x: Horizontal padding
            padding_y: Vertical padding
        """
        self.message = message
        self.padding_x = padding_x
        self.padding_y = padding_y
        self._content_widget: Text | None = None
        self._update_content()

    def _update_content(self) -> None:
        """Update the internal content widget."""
        prefix = "You" if self.message.is_user else self.message.sender
        time_str = self.message.timestamp.strftime("%H:%M")
        header = f"[{time_str}] {prefix}:"
        self._content_widget = Text(
            f"{header}\n{self.message.content}",
            padding_x=self.padding_x,
            padding_y=self.padding_y,
        )

    def update_message(self, message: ChatMessage) -> None:
        """Update the displayed message.

        Args:
            message: The new message to display
        """
        self.message = message
        self._update_content()
        self.invalidate()

    def render(self, width: int) -> list[str]:
        """Render the message widget.

        Args:
            width: The available width

        Returns:
            List of rendered lines
        """
        if self._content_widget is None:
            return []
        return self._content_widget.render(width)

    def handle_input(self, data: str) -> None:
        """Handle input data (no-op for message widget)."""
        pass


class ChannelListWidget(Component):
    """Widget for displaying and selecting channels."""

    def __init__(
        self,
        channels: list[str],
        on_select: Callable[[str], None] | None = None,
        max_visible: int = 10,
    ) -> None:
        """Initialize the channel list widget.

        Args:
            channels: List of channel names
            on_select: Callback when a channel is selected
            max_visible: Maximum number of visible items
        """
        self.channels = channels
        self.on_select = on_select
        self.selected_index = 0
        self.max_visible = max_visible
        self._select_list = self._create_select_list()

    def _create_select_list(self) -> SelectList:
        """Create the underlying SelectList component."""
        items = [
            SelectItem(value=ch, label=ch, description=None)
            for ch in self.channels
        ]
        return SelectList(
            items=items,
            max_visible=self.max_visible,
        )

    def update_channels(self, channels: list[str]) -> None:
        """Update the channel list.

        Args:
            channels: New list of channel names
        """
        self.channels = channels
        self._select_list = self._create_select_list()
        self.invalidate()

    def select_next(self) -> None:
        """Select the next channel."""
        self.selected_index = min(len(self.channels) - 1, self.selected_index + 1)
        self.invalidate()

    def select_previous(self) -> None:
        """Select the previous channel."""
        self.selected_index = max(0, self.selected_index - 1)
        self.invalidate()

    def get_selected(self) -> str | None:
        """Get the currently selected channel.

        Returns:
            The selected channel name or None if empty
        """
        if not self.channels:
            return None
        return self.channels[self.selected_index]

    def render(self, width: int) -> list[str]:
        """Render the channel list.

        Args:
            width: The available width

        Returns:
            List of rendered lines
        """
        return self._select_list.render(width)

    def handle_input(self, data: str) -> None:
        """Handle input for channel navigation.

        Args:
            data: The input data
        """
        if matches_key(data, Key.down):
            self.select_next()
        elif matches_key(data, Key.up):
            self.select_previous()
        elif matches_key(data, Key.enter):
            selected = self.get_selected()
            if selected and self.on_select:
                self.on_select(selected)


class ChatInputWidget(Component):
    """Widget for chat input with submit handling."""

    def __init__(
        self,
        on_submit: Callable[[str], None] | None = None,
        on_escape: Callable[[], None] | None = None,
        prompt: str = "> ",
    ) -> None:
        """Initialize the chat input widget.

        Args:
            on_submit: Callback when text is submitted
            on_escape: Callback when escape is pressed
            prompt: The input prompt
        """
        self.on_submit = on_submit
        self.on_escape = on_escape
        self._input = Input(
            value="",
            prompt=prompt,
            on_submit=self._handle_submit,
            on_escape=self._handle_escape,
        )

    @property
    def focused(self) -> bool:
        return self._input.focused

    @focused.setter
    def focused(self, value: bool) -> None:
        self._input.focused = value

    def _handle_submit(self, text: str) -> None:
        """Handle input submission.

        Args:
            text: The submitted text
        """
        if self.on_submit:
            self.on_submit(text)
        # Clear input after submit
        self._input.set_value("")

    def _handle_escape(self) -> None:
        """Handle escape key."""
        if self.on_escape:
            self.on_escape()

    def get_value(self) -> str:
        """Get the current input value.

        Returns:
            The current input text
        """
        return self._input.get_value()

    def set_value(self, value: str) -> None:
        """Set the input value.

        Args:
            value: The new input value
        """
        self._input.set_value(value)

    def clear(self) -> None:
        """Clear the input."""
        self._input.set_value("")

    def render(self, width: int) -> list[str]:
        """Render the input widget.

        Args:
            width: The available width

        Returns:
            List of rendered lines
        """
        return self._input.render(width)

    def handle_input(self, data: str) -> None:
        """Handle input data.
        Args:
            data: The input data
        """
        self._input.handle_input(data)


class ChatHistoryWidget(Component):
    """Widget for displaying chat message history."""

    def __init__(
        self,
        messages: list[ChatMessage] | None = None,
        max_messages: int = 100,
    ) -> None:
        """Initialize the chat history widget.

        Args:
            messages: Initial list of messages
            max_messages: Maximum number of messages to keep
        """
        self.messages = messages or []
        self.max_messages = max_messages
        self._message_widgets: list[ChatMessageWidget] = []
        self._container = Box(padding_x=0, padding_y=0)
        self._update_widgets()

    def _update_widgets(self) -> None:
        """Update the internal message widgets."""
        self._message_widgets = [
            ChatMessageWidget(msg) for msg in self.messages
        ]
        self._container.clear()
        for widget in self._message_widgets:
            self._container.add_child(widget)

    def add_message(self, message: ChatMessage) -> None:
        """Add a message to the history.

        Args:
            message: The message to add
        """
        self.messages.append(message)
        # Trim to max messages
        if len(self.messages) > self.max_messages:
            self.messages = self.messages[-self.max_messages :]
        self._update_widgets()
        self.invalidate()

    def clear_messages(self) -> None:
        """Clear all messages."""
        self.messages = []
        self._update_widgets()
        self.invalidate()

    def render(self, width: int) -> list[str]:
        """Render the chat history.

        Args:
            width: The available width

        Returns:
            List of rendered lines
        """
        return self._container.render(width)

    def handle_input(self, data: str) -> None:
        """Handle input data (no-op for history widget)."""
        pass


class HeaderWidget(Component):
    """Header widget showing status and current channel."""

    def __init__(
        self,
        title: str = "OpenClaw",
        status: str = "●",
        current_channel: str | None = None,
    ) -> None:
        """Initialize the header widget.

        Args:
            title: The application title
            status: The status indicator
            current_channel: The current channel name
        """
        self.title = title
        self.status = status
        self.current_channel = current_channel
        self._text_widget: Text | None = None
        self._update_content()

    def _update_content(self) -> None:
        """Update the header content."""
        channel_str = f" | {self.current_channel}" if self.current_channel else ""
        content = f"{self.status} {self.title}{channel_str}"
        self._text_widget = Text(content, padding_x=1, padding_y=0)

    def set_status(self, status: str) -> None:
        """Set the status indicator.

        Args:
            status: The new status string
        """
        self.status = status
        self._update_content()
        self.invalidate()

    def set_channel(self, channel: str | None) -> None:
        """Set the current channel.

        Args:
            channel: The new channel name
        """
        self.current_channel = channel
        self._update_content()
        self.invalidate()

    def render(self, width: int) -> list[str]:
        """Render the header.

        Args:
            width: The available width

        Returns:
            List of rendered lines
        """
        if self._text_widget is None:
            return []
        return self._text_widget.render(width)

    def handle_input(self, data: str) -> None:
        """Handle input data (no-op for header widget)."""
        pass
