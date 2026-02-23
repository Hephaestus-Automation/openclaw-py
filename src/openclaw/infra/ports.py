"""Port management utilities."""

import socket
from typing import Optional


def is_port_in_use(port: int, host: str = "localhost") -> bool:
    """Check if a port is already in use.

    Args:
        port: The port number to check.
        host: The host to check on. Defaults to "localhost".

    Returns:
        True if the port is in use, False otherwise.
    """
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        try:
            s.bind((host, port))
            return False
        except OSError:
            return True


def find_available_port(start: int = 8000, end: int = 9000, host: str = "localhost") -> Optional[int]:
    """Find an available port in the given range.

    Args:
        start: The start of the port range (inclusive).
        end: The end of the port range (inclusive).
        host: The host to check on. Defaults to "localhost".

    Returns:
        The first available port, or None if no port is available.
    """
    for port in range(start, end + 1):
        if not is_port_in_use(port, host):
            return port
    return None
