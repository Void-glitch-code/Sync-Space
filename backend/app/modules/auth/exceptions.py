
class InvalidRefreshTokenError(Exception):
    """Raised when a refresh token is invalid or expired."""


class RefreshTokenReuseError(InvalidRefreshTokenError):
    """Raised when an already-revoked refresh token is reused."""
