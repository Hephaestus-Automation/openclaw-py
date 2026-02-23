"""Security module for device pairing and key management."""

from __future__ import annotations

import hashlib
import hmac
import secrets
from dataclasses import dataclass
from typing import Any

from openclaw.infra.errors import RuntimeError


class SecurityError(RuntimeError):
    """Security-related error."""

    def __init__(self, message: str = "Security error") -> None:
        super().__init__(message)


@dataclass
class DevicePairing:
    """Device pairing information."""

    device_id: str
    public_key: str
    paired_at: str
    last_seen: str | None = None


class SecurityManager:
    """Manager for security operations."""

    def __init__(self) -> None:
        self._paired_devices: dict[str, DevicePairing] = {}
        self._audit_log: list[dict[str, Any]] = []

    def generate_pairing_challenge(self) -> str:
        """Generate a random pairing challenge."""
        return secrets.token_urlsafe(32)

    def verify_pairing_response(
        self,
        device_id: str,
        challenge: str,
        response: str,
        public_key: str,
    ) -> bool:
        """Verify a pairing response.

        Returns True if the response is valid.
        """
        # Simple HMAC verification
        expected = hmac.new(
            public_key.encode(),
            challenge.encode(),
            hashlib.sha256,
        ).hexdigest()

        is_valid = hmac.compare_digest(response, expected)

        self._audit_log.append({
            "action": "pairing_verify",
            "device_id": device_id,
            "success": is_valid,
        })

        return is_valid

    def pair_device(self, device_id: str, public_key: str) -> DevicePairing:
        """Pair a new device."""
        from datetime import datetime, timezone

        if device_id in self._paired_devices:
            raise SecurityError(f"Device {device_id} already paired")

        pairing = DevicePairing(
            device_id=device_id,
            public_key=public_key,
            paired_at=datetime.now(timezone.utc).isoformat(),
        )
        self._paired_devices[device_id] = pairing

        self._audit_log.append({
            "action": "device_pair",
            "device_id": device_id,
        })

        return pairing

    def unpair_device(self, device_id: str) -> None:
        """Unpair a device."""
        if device_id not in self._paired_devices:
            raise SecurityError(f"Device {device_id} not found")

        del self._paired_devices[device_id]

        self._audit_log.append({
            "action": "device_unpair",
            "device_id": device_id,
        })

    def is_paired(self, device_id: str) -> bool:
        """Check if a device is paired."""
        return device_id in self._paired_devices

    def get_device(self, device_id: str) -> DevicePairing | None:
        """Get pairing info for a device."""
        return self._paired_devices.get(device_id)

    def list_devices(self) -> list[DevicePairing]:
        """List all paired devices."""
        return list(self._paired_devices.values())

    def verify_token(self, device_id: str, token: str) -> bool:
        """Verify an access token for a device."""
        device = self._paired_devices.get(device_id)
        if not device:
            return False

        # Simple token verification using HMAC
        expected = hmac.new(
            device.public_key.encode(),
            device.device_id.encode(),
            hashlib.sha256,
        ).hexdigest()[:16]

        is_valid = hmac.compare_digest(token, expected)

        self._audit_log.append({
            "action": "token_verify",
            "device_id": device_id,
            "success": is_valid,
        })

        return is_valid

    def generate_token(self, device_id: str) -> str | None:
        """Generate an access token for a device."""
        device = self._paired_devices.get(device_id)
        if not device:
            return None

        return hmac.new(
            device.public_key.encode(),
            device.device_id.encode(),
            hashlib.sha256,
        ).hexdigest()[:16]

    def get_audit_log(self) -> list[dict[str, Any]]:
        """Get the audit log."""
        return self._audit_log.copy()

    @property
    def device_count(self) -> int:
        """Number of paired devices."""
        return len(self._paired_devices)
