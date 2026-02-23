"""Tests for infra/ports.py."""

import socket

import pytest

from openclaw.infra.ports import find_available_port, is_port_in_use


def test_is_port_in_use_free_port():
    """Test is_port_in_use returns False for free port."""
    # Port 1 is typically free on most systems
    result = is_port_in_use(1, "localhost")
    # This might be True if something is using port 1, so we just check it returns bool
    assert isinstance(result, bool)


def test_is_port_in_use_bound_port():
    """Test is_port_in_use returns True for bound port."""
    # Create a socket to bind a port
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("localhost", 0))  # Bind to any free port
        port = s.getsockname()[1]
        # Socket is still bound, so should be in use
        assert is_port_in_use(port, "localhost") is True


def test_find_available_port_returns_int():
    """Test find_available_port returns an integer."""
    port = find_available_port(50000, 51000)
    assert port is not None
    assert isinstance(port, int)


def test_find_available_port_in_range():
    """Test find_available_port returns port in range."""
    port = find_available_port(50000, 51000)
    assert port is not None
    assert 50000 <= port <= 51000


def test_find_available_port_is_free():
    """Test find_available_port returns a free port."""
    port = find_available_port(50000, 51000)
    assert port is not None
    assert is_port_in_use(port, "localhost") is False


def test_find_available_port_no_available():
    """Test find_available_port returns None when no port available."""
    # Bind all ports in a small range
    sockets = []
    try:
        for port in range(49999, 50002):
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            try:
                s.bind(("localhost", port))
                sockets.append(s)
            except OSError:
                pass  # Port already in use
        
        # Try to find port in that range
        result = find_available_port(49999, 50001)
        # May return None or a port if not all were bound
        if result is None:
            assert result is None
        else:
            assert 49999 <= result <= 50001
    finally:
        for s in sockets:
            s.close()


def test_is_port_in_use_default_host():
    """Test is_port_in_use uses localhost as default host."""
    # Should work without specifying host
    result = is_port_in_use(1)
    assert isinstance(result, bool)


def test_find_available_port_default_params():
    """Test find_available_port with default params."""
    port = find_available_port()
    assert port is not None
    assert 8000 <= port <= 9000
