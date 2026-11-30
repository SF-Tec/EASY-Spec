"""
Optosky Verifiers - Input Validation and Type Conversion

This module provides input validation and type conversion for the high-level API.
Following modern best practices:
- Validate inputs (parameters we send TO the DLL)
- Convert types (C types to Pythonic types)
- Trust DLL outputs (no output validation)
- Focus on type safety and conversion
"""

import re
from typing import Optional

from easy_spec.core import Core
from easy_spec.errors import (
    ExternalTriggerError,
    GPIOError,
    IntegrationTimeError,
    # Input validation errors
    OptoskyConfigurationError,
    TemperatureSetError,
)

# ========== INPUT VALIDATION ==========

def verify_serial_number(serial: str) -> str:
    """Validate and normalize spectrometer serial number."""
    if not isinstance(serial, str):
        raise OptoskyConfigurationError(f"Serial number must be a string, got {type(serial).__name__}")

    serial = serial.strip()
    if not serial:
        raise OptoskyConfigurationError("Serial number cannot be empty")

    # Optosky serials are typically alphanumeric, 4-20 characters
    if not re.match(r'^[A-Za-z0-9_-]{4,20}$', serial):
        raise OptoskyConfigurationError(
            f"Invalid serial number format: '{serial}'. "
            "Must be 4-20 alphanumeric characters (A-Z, 0-9, _, -)"
        )

    return serial


def verify_array_size(array_size: int, max_size: int = 4096) -> int:
    """Validate array size parameter for spectrum and wavelength data."""
    if not isinstance(array_size, int):
        raise OptoskyConfigurationError(f"Array size must be an integer, got {type(array_size).__name__}")

    if array_size <= 0:
        raise OptoskyConfigurationError(f"Array size must be positive, got {array_size}")

    if array_size > max_size:
        raise OptoskyConfigurationError(f"Array size {array_size} exceeds maximum {max_size}")

    return array_size


def verify_integration_time(integration_time: int, min_time: Optional[int] = None,
                          max_time: Optional[int] = None) -> int:
    """Validate integration time parameters."""
    if not isinstance(integration_time, int):
        raise IntegrationTimeError(
            integration_time, min_time or 1, max_time or 60000000
        )

    if integration_time <= 0:
        raise IntegrationTimeError(
            integration_time, min_time or 1, max_time or 60000000
        )

    # Apply spectrometer limits if provided
    if min_time is not None and integration_time < min_time:
        raise IntegrationTimeError(integration_time, min_time, max_time or 60000000)

    if max_time is not None and integration_time > max_time:
        raise IntegrationTimeError(integration_time, min_time or 1, max_time)

    return integration_time


def verify_averaging_count(count: int) -> int:
    """Validate spectrum averaging count."""
    if not isinstance(count, int):
        raise OptoskyConfigurationError(f"Averaging count must be an integer, got {type(count).__name__}")

    if count < 1:
        raise OptoskyConfigurationError(f"Averaging count must be at least 1, got {count}")

    if count > 1000:  # Reasonable upper limit
        raise OptoskyConfigurationError(f"Averaging count too high: {count} (max 1000)")

    return count


def verify_temperature_setting(temperature: int, min_temp: int = -20, max_temp: int = 40) -> int:
    """Validate CCD temperature setting."""
    if not isinstance(temperature, int):
        raise TemperatureSetError(temperature, min_temp=min_temp, max_temp=max_temp)

    if temperature < min_temp or temperature > max_temp:
        raise TemperatureSetError(temperature, min_temp=min_temp, max_temp=max_temp)

    return temperature


def verify_trigger_integration_time(integration_time: int, min_time: int = 1000, max_time: int = 60000) -> int:
    """Validate integration time for external trigger operations."""
    if not isinstance(integration_time, int):
        raise ExternalTriggerError(f"Integration time must be an integer, got {type(integration_time).__name__}")

    if integration_time < min_time or integration_time > max_time:
        raise ExternalTriggerError(f"Integration time {integration_time}µs outside valid range ({min_time}-{max_time}µs)")

    return integration_time


def verify_gpio_enable_data(enable_data: int) -> int:
    """Validate GPIO enable data value."""
    if not isinstance(enable_data, int):
        raise GPIOError(f"GPIO enable data must be an integer, got {type(enable_data).__name__}")

    if enable_data < 0:
        raise GPIOError(f"GPIO enable data cannot be negative, got {enable_data}")

    if enable_data > 0xFFFFFFFF:
        raise GPIOError(f"GPIO enable data too large: {enable_data} (max 0xFFFFFFFF)")

    return enable_data


def verify_data_processing_options(smooth_level: int, deduct_dark: bool,
                                 nonlinear_correct: bool, shape_calibration: bool) -> tuple[int, bool, bool, bool]:
    """Validate data processing parameters."""
    if not isinstance(smooth_level, int):
        raise OptoskyConfigurationError(f"Smooth level must be an integer, got {type(smooth_level).__name__}")

    if smooth_level < 0 or smooth_level > 10:
        raise OptoskyConfigurationError(f"Smooth level {smooth_level} outside valid range (0-10)")

    if not isinstance(deduct_dark, bool):
        raise OptoskyConfigurationError(f"Deduct dark must be a boolean, got {type(deduct_dark).__name__}")

    if not isinstance(nonlinear_correct, bool):
        raise OptoskyConfigurationError(f"Nonlinear correct must be a boolean, got {type(nonlinear_correct).__name__}")

    if not isinstance(shape_calibration, bool):
        raise OptoskyConfigurationError(f"Shape calibration must be a boolean, got {type(shape_calibration).__name__}")

    return smooth_level, deduct_dark, nonlinear_correct, shape_calibration


# ========== STATE VERIFICATION ==========

def verify_device_exists(serial: str) -> str:
    """
    Verify that a device exists and is discoverable.
    
    Args:
        serial: Spectrometer serial number
        
    Returns:
        Verified serial number
        
    Raises:
        OptoskyConfigurationError: If device doesn't exist
    """
    verified_serial = verify_serial_number(serial)

    # Check if device exists in discovered devices
    if not Core.find_spectrometer_by_serial(verified_serial):
        raise OptoskyConfigurationError(f"Device '{verified_serial}' not found. Check if device is connected and powered on.")

    return verified_serial


def verify_device_open_and_initialized(serial: str) -> str:
    """
    Verify that a device is open and initialized by testing operations
    that require this state.
    
    Args:
        serial: Spectrometer serial number
        
    Returns:
        Verified serial number
        
    Raises:
        OptoskyConfigurationError: If device is not open and initialized
    """
    verified_serial = verify_device_exists(serial)

    # Test operations that require open and initialized state
    try:
        Core.get_integration_time_minimum_by_serial(verified_serial)
        Core.get_actual_integration_time_by_serial(verified_serial)
    except Exception as e:
        raise OptoskyConfigurationError(
            f"Device '{verified_serial}' is not open and initialized. "
            f"State verification failed: {str(e)}. "
            "Please call open_spectrometer() and initialize_spectrometer() first."
        )

    return verified_serial


# ========== TYPE CONVERSION ==========

def clean_product_name(product_name: Optional[str]) -> str:
    """Convert C string to Python string (no validation)."""
    if product_name is None or not isinstance(product_name, str):
        return "Unknown"

    cleaned_name = product_name.strip('\x00').strip()
    if not cleaned_name:
        return "Unknown"

    return cleaned_name


def convert_spectrum_data(data: Optional[list[int]]) -> list[float]:
    """Convert spectrum data from C int[] to Python float[] (no validation)."""
    if data is None:
        return []

    return [float(val) for val in data]


def convert_wavelength_data(wavelength_data: Optional[list[float]]) -> list[float]:
    """Convert wavelength data from C array to Python list (no validation)."""
    if wavelength_data is None:
        return []

    return list(wavelength_data)


def parse_temperature_data(temp_data: Optional[str]) -> float:
    """Convert temperature data from C string to Python float (no validation)."""
    if temp_data is None or not isinstance(temp_data, str):
        return 0.0

    try:
        temp_str = temp_data.strip('\x00').strip()
        if not temp_str:
            return 0.0

        match = re.search(r'[-+]?\d*\.?\d+', temp_str)
        if not match:
            return 0.0

        return float(match.group())

    except (ValueError, AttributeError):
        return 0.0
