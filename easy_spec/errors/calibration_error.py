"""
Calibration and wavelength errors for Optosky spectrometers.
"""

from typing import Optional


class WavelengthCalibrationError(Exception):
    """Raised when wavelength calibration fails."""

    def __init__(self, serial_number: str = "", reason: str = ""):
        if serial_number:
            message = f"Wavelength calibration failed for spectrometer '{serial_number}'"
        else:
            message = "Wavelength calibration failed"

        if reason:
            message += f": {reason}"
        else:
            message += ". Check spectrometer connection and calibration data."

        super().__init__(message)
        self.serial_number = serial_number
        self.reason = reason


class PixelCalibrationError(Exception):
    """Raised when pixel calibration or range detection fails."""

    def __init__(self, serial_number: str = "", pixel_count: Optional[int] = None):
        if serial_number:
            message = f"Pixel calibration failed for spectrometer '{serial_number}'"
        else:
            message = "Pixel calibration failed"

        if pixel_count is not None:
            message += f" (reported pixel count: {pixel_count})"

        message += ". Spectrometer may not be properly initialized."
        super().__init__(message)
        self.serial_number = serial_number
        self.pixel_count = pixel_count


class DataProcessingError(Exception):
    """Raised when spectrum data processing fails."""

    def __init__(self, operation: str = "", reason: str = ""):
        if operation:
            message = f"Data processing failed during {operation}"
        else:
            message = "Spectrum data processing failed"

        if reason:
            message += f": {reason}"
        else:
            message += ". Check input data and processing parameters."

        super().__init__(message)
        self.operation = operation
        self.reason = reason
