"""
Temperature control errors for Optosky spectrometers.
"""

from typing import Optional


class TemperatureSetError(Exception):
    """Raised when setting CCD temperature fails."""

    def __init__(self, target_temperature: int, serial_number: str = "",
                 min_temp: Optional[int] = None, max_temp: Optional[int] = None):
        if serial_number:
            message = f"Failed to set CCD temperature to {target_temperature}°C for spectrometer '{serial_number}'"
        else:
            message = f"Failed to set CCD temperature to {target_temperature}°C"

        if min_temp is not None and max_temp is not None:
            message += f". Temperature must be between {min_temp}°C and {max_temp}°C"
        elif min_temp is not None:
            message += f". Temperature must be at least {min_temp}°C"
        elif max_temp is not None:
            message += f". Temperature must be at most {max_temp}°C"
        else:
            message += ". Check TEC specifications and spectrometer capabilities."

        super().__init__(message)
        self.target_temperature = target_temperature
        self.serial_number = serial_number
        self.min_temp = min_temp
        self.max_temp = max_temp


class TemperatureReadError(Exception):
    """Raised when reading CCD temperature fails."""

    def __init__(self, serial_number: str = ""):
        if serial_number:
            message = f"Failed to read CCD temperature from spectrometer '{serial_number}'"
        else:
            message = "Failed to read CCD temperature"

        message += ". Check temperature sensor connection and spectrometer status."
        super().__init__(message)
        self.serial_number = serial_number
