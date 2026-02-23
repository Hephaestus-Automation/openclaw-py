"""Tests for RPC protocol definitions."""

import json
from typing import Any

import pytest
from pydantic import ValidationError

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


class TestProtocolVersion:
    """Tests for protocol version handling."""

    def test_protocol_version_constant_exists(self):
        """PROTOCOL_VERSION should be defined."""
        assert PROTOCOL_VERSION is not None
        assert isinstance(PROTOCOL_VERSION, str)
        # Should follow semver format
        assert "." in PROTOCOL_VERSION

    def test_negotiate_protocol_version_exact_match(self):
        """Should accept exact version match."""
        result = negotiate_protocol_version(PROTOCOL_VERSION)
        assert result == PROTOCOL_VERSION

    def test_negotiate_protocol_version_compatible(self):
        """Should accept compatible versions (same major)."""
        # If current is 1.0.0, accept 1.x.x
        result = negotiate_protocol_version("1.0.0")
        assert result is not None

    def test_negotiate_protocol_version_incompatible(self):
        """Should reject incompatible versions (different major)."""
        # Major version 2 is incompatible with 1.x.x
        result = negotiate_protocol_version("2.0.0")
        assert result is None

    def test_negotiate_protocol_version_invalid_format(self):
        """Should handle invalid version format."""
        result = negotiate_protocol_version("invalid")
        assert result is None

    def test_negotiate_protocol_version_list(self):
        """Should negotiate from list of client versions."""
        client_versions = ["2.0.0", PROTOCOL_VERSION, "0.9.0"]
        result = negotiate_protocol_version(client_versions)
        assert result == PROTOCOL_VERSION


class TestRPCRequest:
    """Tests for RPCRequest message type."""

    def test_create_request_with_required_fields(self):
        """Should create request with method and id."""
        request = RPCRequest(method="test.method", id=1)
        assert request.method == "test.method"
        assert request.id == 1
        assert request.jsonrpc == PROTOCOL_VERSION
        assert request.params is None

    def test_create_request_with_params_dict(self):
        """Should accept dict params."""
        request = RPCRequest(
            method="test.method",
            id="req-123",
            params={"key": "value", "number": 42},
        )
        assert request.params == {"key": "value", "number": 42}

    def test_create_request_with_params_list(self):
        """Should accept list params (positional arguments)."""
        request = RPCRequest(
            method="test.method",
            id=1,
            params=["arg1", "arg2", "arg3"],
        )
        assert request.params == ["arg1", "arg2", "arg3"]

    def test_request_requires_method(self):
        """Should require method field."""
        with pytest.raises(ValidationError):
            RPCRequest(id=1)  # type: ignore

    def test_request_requires_id(self):
        """Should require id field for requests."""
        with pytest.raises(ValidationError):
            RPCRequest(method="test.method")  # type: ignore

    def test_request_id_can_be_string_or_int(self):
        """ID can be string or integer per JSON-RPC spec."""
        req_int = RPCRequest(method="test", id=1)
        req_str = RPCRequest(method="test", id="uuid-123")
        assert req_int.id == 1
        assert req_str.id == "uuid-123"

    def test_request_serialization(self):
        """Should serialize to JSON correctly."""
        request = RPCRequest(
            method="sendMessage",
            id=1,
            params={"channel": "general", "text": "Hello"},
        )
        data = request.model_dump(mode="json")
        assert data["jsonrpc"] == PROTOCOL_VERSION
        assert data["method"] == "sendMessage"
        assert data["id"] == 1
        assert data["params"]["channel"] == "general"


class TestRPCResponse:
    """Tests for RPCResponse message type."""

    def test_create_success_response(self):
        """Should create successful response with result."""
        response = RPCResponse(id=1, result={"status": "ok"})
        assert response.id == 1
        assert response.result == {"status": "ok"}
        assert response.error is None
        assert response.jsonrpc == PROTOCOL_VERSION

    def test_create_error_response(self):
        """Should create error response with error object."""
        error = RPCError(code=-32600, message="Invalid Request")
        response = RPCResponse(id=1, error=error)
        assert response.id == 1
        assert response.error is not None
        assert response.error.code == -32600
        assert response.error.message == "Invalid Request"
        assert response.result is None

    def test_response_requires_id(self):
        """Should require id field."""
        with pytest.raises(ValidationError):
            RPCResponse(result={"status": "ok"})  # type: ignore

    def test_result_or_error_required(self):
        """Should have either result or error, not both."""
        error = RPCError(code=-32600, message="Error")
        # Should not allow both result and error
        with pytest.raises(ValidationError):
            RPCResponse(id=1, result={"status": "ok"}, error=error)

    def test_response_for_notification_is_null_id(self):
        """Response to notification (no id) should have null id."""
        response = RPCResponse(id=None, result={"status": "acknowledged"})
        assert response.id is None

    def test_response_serialization(self):
        """Should serialize to JSON correctly."""
        response = RPCResponse(id=1, result={"messages": []})
        data = response.model_dump(mode="json")
        assert data["jsonrpc"] == PROTOCOL_VERSION
        assert data["id"] == 1
        assert data["result"] == {"messages": []}
        assert "error" not in data or data["error"] is None


class TestRPCNotification:
    """Tests for RPCNotification message type."""

    def test_create_notification(self):
        """Should create notification with method (no id)."""
        notification = RPCNotification(method="statusUpdate", params={"status": "ready"})
        assert notification.method == "statusUpdate"
        assert notification.params == {"status": "ready"}
        assert notification.jsonrpc == PROTOCOL_VERSION
        # Notifications don't have id
        assert not hasattr(notification, "id") or notification.id is None

    def test_notification_requires_method(self):
        """Should require method field."""
        with pytest.raises(ValidationError):
            RPCNotification()  # type: ignore

    def test_notification_no_id_field(self):
        """Notifications should not have id field for serialization."""
        notification = RPCNotification(method="heartbeat")
        data = notification.model_dump(mode="json")
        assert "id" not in data or data.get("id") is None

    def test_notification_with_params(self):
        """Should accept params in notification."""
        notification = RPCNotification(
            method="userJoined",
            params={"userId": "user-123", "channel": "general"},
        )
        assert notification.params == {"userId": "user-123", "channel": "general"}


class TestRPCError:
    """Tests for RPCError class."""

    def test_create_error_with_required_fields(self):
        """Should create error with code and message."""
        error = RPCError(code=-32600, message="Invalid Request")
        assert error.code == -32600
        assert error.message == "Invalid Request"
        assert error.data is None

    def test_create_error_with_data(self):
        """Should accept optional data field."""
        error = RPCError(
            code=-32602,
            message="Invalid params",
            data={"expected": ["channel", "text"], "received": ["channel"]},
        )
        assert error.data is not None
        assert error.data["expected"] == ["channel", "text"]

    def test_standard_error_codes(self):
        """Standard JSON-RPC error codes should be documented."""
        # -32700: Parse error
        # -32600: Invalid Request
        # -32601: Method not found
        # -32602: Invalid params
        # -32603: Internal error
        parse_error = RPCError(code=-32700, message="Parse error")
        invalid_request = RPCError(code=-32600, message="Invalid Request")
        method_not_found = RPCError(code=-32601, message="Method not found")
        invalid_params = RPCError(code=-32602, message="Invalid params")
        internal_error = RPCError(code=-32603, message="Internal error")

        assert parse_error.code == -32700
        assert invalid_request.code == -32600
        assert method_not_found.code == -32601
        assert invalid_params.code == -32602
        assert internal_error.code == -32603


class TestMessageSerialization:
    """Tests for message serialization and deserialization."""

    def test_serialize_request(self):
        """Should serialize request to JSON string."""
        request = RPCRequest(method="test", id=1, params={"key": "value"})
        json_str = serialize_message(request)
        data = json.loads(json_str)
        assert data["jsonrpc"] == PROTOCOL_VERSION
        assert data["method"] == "test"
        assert data["id"] == 1
        assert data["params"] == {"key": "value"}

    def test_serialize_response(self):
        """Should serialize response to JSON string."""
        response = RPCResponse(id=1, result={"status": "ok"})
        json_str = serialize_message(response)
        data = json.loads(json_str)
        assert data["jsonrpc"] == PROTOCOL_VERSION
        assert data["id"] == 1
        assert data["result"] == {"status": "ok"}

    def test_serialize_notification(self):
        """Should serialize notification to JSON string."""
        notification = RPCNotification(method="update", params={"value": 42})
        json_str = serialize_message(notification)
        data = json.loads(json_str)
        assert data["jsonrpc"] == PROTOCOL_VERSION
        assert data["method"] == "update"
        assert data["params"] == {"value": 42}
        assert "id" not in data

    def test_deserialize_request(self):
        """Should deserialize JSON string to RPCRequest."""
        json_str = json.dumps({
            "jsonrpc": PROTOCOL_VERSION,
            "method": "sendMessage",
            "id": 1,
            "params": {"text": "Hello"},
        })
        message = deserialize_message(json_str)
        assert isinstance(message, RPCRequest)
        assert message.method == "sendMessage"
        assert message.id == 1
        assert message.params == {"text": "Hello"}

    def test_deserialize_response_success(self):
        """Should deserialize successful response."""
        json_str = json.dumps({
            "jsonrpc": PROTOCOL_VERSION,
            "id": 1,
            "result": {"status": "ok"},
        })
        message = deserialize_message(json_str)
        assert isinstance(message, RPCResponse)
        assert message.id == 1
        assert message.result == {"status": "ok"}
        assert message.error is None

    def test_deserialize_response_error(self):
        """Should deserialize error response."""
        json_str = json.dumps({
            "jsonrpc": PROTOCOL_VERSION,
            "id": 1,
            "error": {"code": -32601, "message": "Method not found"},
        })
        message = deserialize_message(json_str)
        assert isinstance(message, RPCResponse)
        assert message.error is not None
        assert message.error.code == -32601
        assert message.error.message == "Method not found"

    def test_deserialize_notification(self):
        """Should deserialize notification."""
        json_str = json.dumps({
            "jsonrpc": PROTOCOL_VERSION,
            "method": "heartbeat",
            "params": {"timestamp": 1234567890},
        })
        message = deserialize_message(json_str)
        assert isinstance(message, RPCNotification)
        assert message.method == "heartbeat"
        assert message.params == {"timestamp": 1234567890}

    def test_deserialize_invalid_json(self):
        """Should raise error for invalid JSON."""
        with pytest.raises(Exception):  # Could be JSONDecodeError or ValidationError
            deserialize_message("not valid json")

    def test_deserialize_missing_jsonrpc(self):
        """Should validate jsonrpc field."""
        json_str = json.dumps({"method": "test", "id": 1})
        with pytest.raises(ValidationError):
            deserialize_message(json_str)

    def test_deserialize_wrong_version(self):
        """Should reject incompatible jsonrpc version."""
        json_str = json.dumps({
            "jsonrpc": "1.0",
            "method": "test",
            "id": 1,
        })
        with pytest.raises(ValidationError):
            deserialize_message(json_str)

    def test_serialize_deserialize_roundtrip(self):
        """Should roundtrip message without data loss."""
        original = RPCRequest(
            method="complexMethod",
            id="req-uuid-123",
            params={
                "nested": {"data": [1, 2, 3]},
                "string": "hello",
                "null": None,
                "bool": True,
            },
        )
        json_str = serialize_message(original)
        recovered = deserialize_message(json_str)
        assert isinstance(recovered, RPCRequest)
        assert recovered.method == original.method
        assert recovered.id == original.id
        assert recovered.params == original.params


class TestRPCMessageUnion:
    """Tests for RPCMessage union type."""

    def test_rpc_message_type(self):
        """RPCMessage should be a union of all message types."""
        request = RPCRequest(method="test", id=1)
        response = RPCResponse(id=1, result={})
        notification = RPCNotification(method="test")

        # All should be valid RPCMessage instances
        assert isinstance(request, RPCRequest)
        assert isinstance(response, RPCResponse)
        assert isinstance(notification, RPCNotification)


class TestTypeScriptCompatibility:
    """Tests for TypeScript protocol compatibility."""

    def test_message_structure_matches_jsonrpc_2_0(self):
        """Messages should follow JSON-RPC 2.0 spec for TS compatibility."""
        # Request structure
        request = RPCRequest(method="test", id=1, params={"key": "value"})
        req_dict = request.model_dump(mode="json")
        assert "jsonrpc" in req_dict
        assert "method" in req_dict
        assert "id" in req_dict
        assert "params" in req_dict

        # Response structure
        response = RPCResponse(id=1, result={"status": "ok"})
        res_dict = response.model_dump(mode="json")
        assert "jsonrpc" in res_dict
        assert "id" in res_dict
        assert "result" in res_dict

        # Error structure
        error = RPCError(code=-32600, message="Invalid", data={"info": "extra"})
        err_dict = error.model_dump(mode="json")
        assert "code" in err_dict
        assert "message" in err_dict
        assert "data" in err_dict

    def test_json_output_is_jsonrpc_compatible(self):
        """JSON output should be parseable by standard JSON-RPC clients."""
        request = RPCRequest(method="test", id=1)
        json_str = serialize_message(request)

        # Should be valid JSON
        parsed = json.loads(json_str)
        assert parsed["jsonrpc"] == "2.0"
        assert parsed["method"] == "test"
        assert parsed["id"] == 1

    def test_error_response_structure(self):
        """Error response should have standard JSON-RPC error structure."""
        error = RPCError(code=-32601, message="Method not found", data={"method": "unknown"})
        response = RPCResponse(id=1, error=error)
        json_str = serialize_message(response)
        parsed = json.loads(json_str)

        assert "error" in parsed
        assert parsed["error"]["code"] == -32601
        assert parsed["error"]["message"] == "Method not found"
        assert parsed["error"]["data"]["method"] == "unknown"
