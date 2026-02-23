"""Session management for OpenClaw Gateway."""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any

import structlog

from openclaw.types import ChannelType, Session, SessionState

logger = structlog.get_logger(__name__)


class SessionManager:
    """Manages client sessions for the Gateway."""

    def __init__(self) -> None:
        """Initialize the session manager."""
        self._sessions: dict[str, Session] = {}

    def create_session(
        self,
        connection_id: str,
        channel: ChannelType | None = None,
        user_id: str | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> Session:
        """Create a new session for a connection.

        Args:
            connection_id: The WebSocket connection ID.
            channel: Optional channel type.
            user_id: Optional user ID.
            metadata: Optional metadata dictionary.

        Returns:
            The created Session.
        """
        session_id = str(uuid.uuid4())
        meta = metadata.copy() if metadata else {}
        meta["connection_id"] = connection_id

        session = Session(
            id=session_id,
            state=SessionState.ACTIVE,
            channel=channel,
            user_id=user_id,
            metadata=meta,
            created_at=datetime.utcnow(),
            last_activity=datetime.utcnow(),
        )

        self._sessions[session_id] = session
        logger.info("session_created", session_id=session_id, connection_id=connection_id)
        return session

    def get_session(self, session_id: str) -> Session | None:
        """Get a session by ID.

        Args:
            session_id: The session ID.

        Returns:
            The Session or None if not found.
        """
        return self._sessions.get(session_id)

    def get_session_by_connection(self, connection_id: str) -> Session | None:
        """Get a session by connection ID.

        Args:
            connection_id: The WebSocket connection ID.

        Returns:
            The Session or None if not found.
        """
        for session in self._sessions.values():
            if session.metadata.get("connection_id") == connection_id:
                return session
        return None

    def update_session(
        self,
        session_id: str,
        state: SessionState | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> Session | None:
        """Update a session's state and/or metadata.

        Args:
            session_id: The session ID.
            state: Optional new state.
            metadata: Optional metadata to merge.

        Returns:
            The updated Session or None if not found.
        """
        session = self._sessions.get(session_id)
        if session is None:
            return None

        if state is not None:
            session.state = state

        if metadata is not None:
            session.metadata.update(metadata)

        session.last_activity = datetime.utcnow()
        logger.info("session_updated", session_id=session_id, state=session.state.value)
        return session

    def close_session(self, session_id: str) -> bool:
        """Close a session.

        Args:
            session_id: The session ID.

        Returns:
            True if session was found and closed, False otherwise.
        """
        session = self._sessions.get(session_id)
        if session is None:
            return False

        session.state = SessionState.CLOSED
        logger.info("session_closed", session_id=session_id)
        return True

    def get_active_sessions(self) -> list[Session]:
        """Get all active (non-closed) sessions.

        Returns:
            List of active sessions.
        """
        return [s for s in self._sessions.values() if s.state != SessionState.CLOSED]

    def get_sessions_by_channel(self, channel: ChannelType) -> list[Session]:
        """Get all sessions for a specific channel.

        Args:
            channel: The channel type.

        Returns:
            List of sessions for that channel.
        """
        return [s for s in self._sessions.values() if s.channel == channel]

    @property
    def session_count(self) -> int:
        """Get the total number of sessions.

        Returns:
            Total session count.
        """
        return len(self._sessions)
