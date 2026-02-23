"""Gateway module for OpenClaw."""

from openclaw.gateway.events import EventEmitter
from openclaw.gateway.rpc import (
    PROTOCOL_VERSION,
    RPCError,
    RPCMessage,
    RPCNotification,
    RPCRequest,
    RPCResponse,
    deserialize_message,
    negotiate_protocol_version,
    serialize_message,
)
from openclaw.gateway.server import GatewayServer
from openclaw.gateway.session import SessionManager

__all__ = [
    "GatewayServer",
    "PROTOCOL_VERSION",
    "RPCRequest",
    "RPCResponse",
    "RPCNotification",
    "RPCError",
    "RPCMessage",
    "serialize_message",
    "deserialize_message",
    "negotiate_protocol_version",
    "SessionManager",
    "EventEmitter",
]
