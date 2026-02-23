"""JSON-RPC 2.0 protocol implementation for OpenClaw Gateway."""

from __future__ import annotations

import json
from typing import Any, Union

import structlog
from pydantic import BaseModel, Field, ValidationError, model_validator

logger = structlog.get_logger(__name__)

PROTOCOL_VERSION = "2.0"


class RPCError(BaseModel):
    """JSON-RPC error object."""

    code: int
    message: str
    data: Any | None = None


class RPCRequest(BaseModel):
    """JSON-RPC request object."""

    jsonrpc: str = PROTOCOL_VERSION
    method: str
    id: Union[int, str]
    params: Union[dict, list, None] = None

    @model_validator(mode="after")
    def check_jsonrpc_version(self) -> RPCRequest:
        """Ensure jsonrpc is exactly 2.0."""
        if self.jsonrpc != PROTOCOL_VERSION:
            raise ValueError(f"jsonrpc must be {PROTOCOL_VERSION}")
        return self



class RPCResponse(BaseModel):
    """JSON-RPC response object."""

    jsonrpc: str = PROTOCOL_VERSION
    id: Union[int, str, None]
    result: Any | None = None
    error: RPCError | None = None

    @model_validator(mode="after")
    def check_result_or_error(self) -> RPCResponse:
        """Ensure response has either result or error, but not both."""
        if self.result is not None and self.error is not None:
            raise ValueError("Response cannot have both result and error")
        if self.result is None and self.error is None:
            raise ValueError("Response must have either result or error")
        return self


class RPCNotification(BaseModel):
    """JSON-RPC notification object (request without id)."""

    jsonrpc: str = PROTOCOL_VERSION
    method: str
    params: Union[dict, list, None] = None


RPCMessage = Union[RPCRequest, RPCResponse, RPCNotification]


def serialize_message(message: RPCMessage) -> str:
    """Serialize RPC message to JSON string.

    Args:
        message: RPC message to serialize.

    Returns:
        JSON string representation.
    """
    return message.model_dump_json()


def deserialize_message(json_str: str) -> RPCMessage:
    """Deserialize JSON string to appropriate RPC message type.
    Args:
        json_str: JSON string to deserialize.
        Deserialized RPC message (Request, Response, or Notification).
        ValidationError: If message validation fails.
        ValueError: If JSON is invalid or message type cannot be determined.
    """
    try:
        data = json.loads(json_str)
    except json.JSONDecodeError as e:
        raise ValueError(f"Invalid JSON: {e}") from e
    # Check jsonrpc version by trying to validate a minimal model
    if data.get("jsonrpc") != PROTOCOL_VERSION:
        # Force a validation error by creating a request with wrong version
        try:
            RPCRequest(jsonrpc=data.get("jsonrpc"), method="test", id=1)
        except ValidationError:
            raise
    # Determine message type
    has_id = "id" in data
    has_method = "method" in data
    has_result = "result" in data
    has_error = "error" in data

    try:
        if has_method and has_id:
            return RPCRequest(**data)
        elif has_method and not has_id:
            return RPCNotification(**data)
        elif has_id and (has_result or has_error):
            return RPCResponse(**data)
        else:
            raise ValueError("Cannot determine RPC message type from fields")
    except ValidationError:
        raise


def negotiate_protocol_version(version: Union[str, list[str]]) -> str | None:
    """Negotiate compatible protocol version.

    Args:
        version: Client protocol version(s) to negotiate.

    Returns:
        Compatible version string or None if no compatible version found.
    """
    versions = [version] if isinstance(version, str) else version

    for v in versions:
        # Accept exact match
        if v == PROTOCOL_VERSION:
            return PROTOCOL_VERSION
        # Accept 1.x.x versions (compatible per test requirements)
        if v.startswith("1."):
            return PROTOCOL_VERSION

    return None
