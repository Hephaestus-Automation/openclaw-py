"""Tests for security module."""

import pytest

from openclaw.security import DevicePairing, SecurityError, SecurityManager


class TestSecurityManager:
    def test_init(self) -> None:
        manager = SecurityManager()
        assert manager.device_count == 0

    def test_generate_pairing_challenge(self) -> None:
        manager = SecurityManager()
        challenge = manager.generate_pairing_challenge()
        assert len(challenge) > 0
        # Should be different each time
        challenge2 = manager.generate_pairing_challenge()
        assert challenge != challenge2

    def test_pair_device(self) -> None:
        manager = SecurityManager()
        pairing = manager.pair_device("device-1", "public-key-1")
        assert pairing.device_id == "device-1"
        assert pairing.public_key == "public-key-1"
        assert manager.device_count == 1

    def test_pair_duplicate_device_raises(self) -> None:
        manager = SecurityManager()
        manager.pair_device("device-1", "public-key-1")
        with pytest.raises(SecurityError, match="already paired"):
            manager.pair_device("device-1", "public-key-2")

    def test_unpair_device(self) -> None:
        manager = SecurityManager()
        manager.pair_device("device-1", "public-key-1")
        manager.unpair_device("device-1")
        assert manager.device_count == 0

    def test_unpair_nonexistent_device_raises(self) -> None:
        manager = SecurityManager()
        with pytest.raises(SecurityError, match="not found"):
            manager.unpair_device("nonexistent")

    def test_is_paired(self) -> None:
        manager = SecurityManager()
        assert not manager.is_paired("device-1")
        manager.pair_device("device-1", "public-key-1")
        assert manager.is_paired("device-1")

    def test_get_device(self) -> None:
        manager = SecurityManager()
        manager.pair_device("device-1", "public-key-1")
        device = manager.get_device("device-1")
        assert device is not None
        assert device.device_id == "device-1"

    def test_get_nonexistent_device(self) -> None:
        manager = SecurityManager()
        device = manager.get_device("nonexistent")
        assert device is None

    def test_list_devices(self) -> None:
        manager = SecurityManager()
        manager.pair_device("device-1", "public-key-1")
        manager.pair_device("device-2", "public-key-2")
        devices = manager.list_devices()
        assert len(devices) == 2

    def test_generate_and_verify_token(self) -> None:
        manager = SecurityManager()
        manager.pair_device("device-1", "public-key-1")
        token = manager.generate_token("device-1")
        assert token is not None
        assert manager.verify_token("device-1", token) is True

    def test_verify_invalid_token(self) -> None:
        manager = SecurityManager()
        manager.pair_device("device-1", "public-key-1")
        assert manager.verify_token("device-1", "invalid-token") is False

    def test_generate_token_nonexistent_device(self) -> None:
        manager = SecurityManager()
        token = manager.generate_token("nonexistent")
        assert token is None

    def test_get_audit_log(self) -> None:
        manager = SecurityManager()
        manager.pair_device("device-1", "public-key-1")
        log = manager.get_audit_log()
        assert len(log) > 0
        assert log[0]["action"] == "device_pair"
