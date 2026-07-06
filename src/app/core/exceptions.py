"""Custom application exceptions."""


class AppError(Exception):
    """Base class for application-level errors."""


class ConfigurationError(AppError):
    """Raised when the application configuration is invalid."""


class ExternalServiceError(AppError):
    """Raised when an external integration fails."""
