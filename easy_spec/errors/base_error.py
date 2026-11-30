"""
Base exception classes for Optosky v2 library.

Provides configuration error handling for the Optosky spectroscopy library.
"""


class OptoskyConfigurationError(Exception):
    """Base exception for configuration and parameter errors."""

    def __init__(self, message: str = "Configuration error occurred"):
        self.message = message
        super().__init__(self.message)
