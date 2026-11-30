"""
Exception hierarchy for Optosky v2.

Comprehensive error handling for optical spectroscopy operations with 
Optosky spectrometers. Organized by functional domain.
"""

# Base errors
from .base_error import OptoskyConfigurationError

# Calibration and wavelength errors
from .calibration_error import (
    DataProcessingError,
    PixelCalibrationError,
    WavelengthCalibrationError,
)

# External trigger and GPIO errors
from .external_trigger_error import (
    ExternalTriggerError,
    GPIOError,
)

# Spectrometer connection and management errors
from .spectrometer_connection_error import (
    SpectrometerCloseError,
    SpectrometerInitializationError,
    SpectrometerOpenError,
)

# Spectrometer discovery errors
from .spectrometer_not_found import SpectrometerNotFoundError

# Spectrum acquisition errors
from .spectrum_acquisition_error import (
    IntegrationTimeError,
    SpectrumAcquisitionError,
    SpectrumReadError,
)

# Temperature control errors
from .temperature_control_error import (
    TemperatureReadError,
    TemperatureSetError,
)

__all__ = [
    # Base errors
    "OptoskyConfigurationError",

    # Spectrometer errors
    "SpectrometerNotFoundError",
    "SpectrometerOpenError",
    "SpectrometerCloseError",
    "SpectrometerInitializationError",

    # Spectrum errors
    "SpectrumAcquisitionError",
    "IntegrationTimeError",
    "SpectrumReadError",

    # Calibration errors
    "WavelengthCalibrationError",
    "PixelCalibrationError",
    "DataProcessingError",

    # Temperature errors
    "TemperatureSetError",
    "TemperatureReadError",

    # Trigger errors
    "ExternalTriggerError",
    "GPIOError",
]
