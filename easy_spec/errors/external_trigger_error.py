"""
External trigger and GPIO errors for Optosky spectrometers.
"""

from typing import Optional


class ExternalTriggerError(Exception):
    """Raised when external trigger operations fail."""

    def __init__(self, operation: str = "trigger", serial_number: str = ""):
        if serial_number:
            message = f"External trigger {operation} failed for spectrometer '{serial_number}'"
        else:
            message = f"External trigger {operation} failed"

        message += ". Check trigger signal connection and configuration."
        super().__init__(message)
        self.operation = operation
        self.serial_number = serial_number


class GPIOError(Exception):
    """Raised when GPIO operations fail."""

    def __init__(self, operation: str = "control", serial_number: str = "", pin: Optional[int] = None):
        if serial_number:
            message = f"GPIO {operation} failed for spectrometer '{serial_number}'"
        else:
            message = f"GPIO {operation} failed"

        if pin is not None:
            message += f" (pin {pin})"

        message += ". Check GPIO connections and spectrometer configuration."
        super().__init__(message)
        self.operation = operation
        self.serial_number = serial_number
        self.pin = pin
