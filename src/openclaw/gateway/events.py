"""Event emitter system for OpenClaw Gateway."""

from __future__ import annotations

import asyncio
from typing import Any, Awaitable, Callable

import structlog

from openclaw.types import Event, EventType

logger = structlog.get_logger(__name__)

EventHandler = Callable[[Event], Awaitable[None]]


class EventEmitter:
    """Event emitter with pub/sub pattern for Gateway events."""

    def __init__(self) -> None:
        """Initialize the event emitter."""
        self._handlers: dict[EventType, list[EventHandler]] = {}
        self._once_handlers: dict[EventType, list[EventHandler]] = {}

    def on(self, event_type: EventType, handler: EventHandler) -> None:
        """Register a persistent event handler.

        Args:
            event_type: The event type to listen for.
            handler: The async handler function.
        """
        if event_type not in self._handlers:
            self._handlers[event_type] = []
        self._handlers[event_type].append(handler)
        logger.debug("handler_registered", event_type=event_type.value, persistent=True)

    def off(self, event_type: EventType, handler: EventHandler | None = None) -> None:
        """Unregister an event handler.

        Args:
            event_type: The event type.
            handler: The specific handler to remove. If None, removes all handlers.
        """
        if handler is None:
            # Remove all handlers for this event type
            self._handlers.pop(event_type, None)
            self._once_handlers.pop(event_type, None)
            logger.debug("all_handlers_removed", event_type=event_type.value)
        else:
            # Remove specific handler
            if event_type in self._handlers:
                try:
                    self._handlers[event_type].remove(handler)
                    logger.debug("handler_removed", event_type=event_type.value)
                except ValueError:
                    pass  # Handler not in list
            # Also remove from once handlers if present
            if event_type in self._once_handlers:
                try:
                    self._once_handlers[event_type].remove(handler)
                except ValueError:
                    pass

    def once(self, event_type: EventType, handler: EventHandler) -> None:
        """Register a one-time event handler.

        Args:
            event_type: The event type to listen for.
            handler: The async handler function.
        """
        if event_type not in self._once_handlers:
            self._once_handlers[event_type] = []
        self._once_handlers[event_type].append(handler)
        logger.debug("handler_registered", event_type=event_type.value, persistent=False)

    async def emit(self, event: Event) -> None:
        """Emit an event to all registered handlers.

        Args:
            event: The event to emit.
        """
        event_type = event.type
        handlers = self._handlers.get(event_type, []).copy()
        once_handlers = self._once_handlers.get(event_type, []).copy()

        # Clear once handlers before calling them
        if once_handlers:
            self._once_handlers[event_type] = []

        all_handlers = handlers + once_handlers

        for handler in all_handlers:
            try:
                await handler(event)
            except Exception as e:
                logger.error(
                    "handler_error",
                    event_type=event_type.value,
                    error=str(e),
                )

    def listener_count(self, event_type: EventType) -> int:
        """Get the number of listeners for an event type.

        Args:
            event_type: The event type.

        Returns:
            Total number of handlers (persistent + once).
        """
        persistent = len(self._handlers.get(event_type, []))
        once = len(self._once_handlers.get(event_type, []))
        return persistent + once

    def remove_all_listeners(self, event_type: EventType | None = None) -> None:
        """Remove all listeners.

        Args:
            event_type: If provided, removes listeners only for that type.
                       If None, removes all listeners for all types.
        """
        if event_type is None:
            self._handlers.clear()
            self._once_handlers.clear()
            logger.debug("all_listeners_cleared")
        else:
            self._handlers.pop(event_type, None)
            self._once_handlers.pop(event_type, None)
            logger.debug("listeners_cleared", event_type=event_type.value)
