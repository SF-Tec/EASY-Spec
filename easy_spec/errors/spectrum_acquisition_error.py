"""
Spectrum acquisition errors for Optosky spectrometers.
"""

from typing import Optional


class SpectrumAcquisitionError(Exception):
    """Raised when spectrum acquisition fails."""

    def __init__(self, message: str = "Spectrum acquisition failed"):
        super().__init__(message)


class IntegrationTimeError(Exception):
    """Raised when integration time parameters are invalid."""

    def __init__(self, integration_time: int, min_time: Optional[int] = None, max_time: Optional[int] = None):
        message = f"Invalid integration time: {integration_time}µs"

        if min_time is not None and max_time is not None:
            message += f". Must be between {min_time}µs and {max_time}µs"
        elif min_time is not None:
            message += f". Must be at least {min_time}µs"
        elif max_time is not None:
            message += f". Must be at most {max_time}µs"

        super().__init__(message)
        self.integration_time = integration_time
        self.min_time = min_time
        self.max_time = max_time


class SpectrumReadError(Exception):
    """Raised when reading spectrum data fails."""

    def __init__(self, serial_number: str = "", error_details: str = ""):
        if serial_number:
            message = f"Failed to read spectrum data from spectrometer '{serial_number}'"
        else:
            message = "Failed to read spectrum data"

        if error_details:
            message += f": {error_details}"
        else:
            message += ". Check spectrometer connection and ensure acquisition is complete."

        super().__init__(message)
        self.serial_number = serial_number
        self.error_details = error_details
