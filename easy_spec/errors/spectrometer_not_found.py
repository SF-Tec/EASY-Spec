"""
Spectrometer not found error.
"""


class SpectrometerNotFoundError(Exception):
    """Raised when a spectrometer is not found."""

    def __init__(self, serial_number: str = ""):
        if serial_number:
            message = (
                f"Optosky spectrometer '{serial_number}' not found. "
                "Check connection and serial number."
            )
        else:
            message = "No Optosky spectrometers found. Check USB connections."
        super().__init__(message)
        self.serial_number = serial_number
