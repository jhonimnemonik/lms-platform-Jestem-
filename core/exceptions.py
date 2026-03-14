"""
Custom exceptions for the project.
"""


class EnrollmentError(Exception):
    """Raised when enrollment operation fails."""
    pass


class AccessDeniedError(Exception):
    """Raised when user doesn't have access to a resource."""
    pass
