"""Custom exception hierarchy for OpenClaw."""


class OpenClawError(Exception):
    """Base exception for all OpenClaw errors."""

    def __init__(self, message: str = "An OpenClaw error occurred") -> None:
        self.message = message
        super().__init__(self.message)


class ConfigError(OpenClawError):
    """Configuration-related errors."""

    def __init__(self, message: str = "Configuration error") -> None:
        super().__init__(message)


class RuntimeError(OpenClawError):  # noqa: A001
    """Runtime-related errors."""

    def __init__(self, message: str = "Runtime error") -> None:
        super().__init__(message)


class ChannelError(OpenClawError):
    """Channel-related errors."""

    def __init__(self, message: str = "Channel error") -> None:
        super().__init__(message)


class GatewayError(OpenClawError):
    """Gateway-related errors."""

    def __init__(self, message: str = "Gateway error") -> None:
        super().__init__(message)
