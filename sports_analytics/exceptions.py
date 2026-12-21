"""Typed exceptions for the platform."""
class SportsAnalyticsError(Exception):
    """Base error."""
class ValidationError(SportsAnalyticsError, ValueError):
    """Input failed validation."""
class NotFoundError(SportsAnalyticsError, LookupError):
    """Referenced entity does not exist."""
class DuplicateError(SportsAnalyticsError, ValueError):
    """Entity id already exists."""
class StorageError(SportsAnalyticsError, OSError):
    """Persistence failure."""
class InsufficientDataError(SportsAnalyticsError, ValueError):
    """Not enough data for the requested computation."""
