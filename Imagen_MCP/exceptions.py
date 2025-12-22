"""Custom exceptions for Imagen MCP Server."""


class ImagenMCPError(Exception):
    """Base exception for Imagen MCP errors."""

    pass


class ConfigurationError(ImagenMCPError):
    """Configuration-related errors."""

    pass


class AuthenticationError(ImagenMCPError):
    """API authentication failures."""

    pass


class RateLimitError(ImagenMCPError):
    """Rate limit exceeded."""

    def __init__(self, message: str, retry_after: int | None = None):
        super().__init__(message)
        self.retry_after = retry_after


class InvalidRequestError(ImagenMCPError):
    """Invalid request parameters."""

    pass


class GenerationError(ImagenMCPError):
    """Image generation failures."""

    pass


class SessionError(ImagenMCPError):
    """Session management errors."""

    pass


class SessionNotFoundError(SessionError):
    """Session not found."""

    pass


class SessionExpiredError(SessionError):
    """Session has expired."""

    pass
