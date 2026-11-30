"""
Calibration and wavelength functions with input validation and type conversion.

Simple wrapper functions around core calibration functions with input validation
and type conversion. Trusts DLL outputs.
"""

from typing import List, Tuple

from easy_spec.core import Core
from easy_spec.errors import (
    DataProcessingError,
    PixelCalibrationError,
)

from . import verifiers as verify


class Calibration:
    """
    Calibration and wavelength functions with input validation and type conversion.
    
    Provides wrapper functions around core calibration functions with input validation.
    Trusts DLL outputs and focuses on type conversion.
    """

    @staticmethod
    def get_wavelengths(serial: str, array_size: int = 2048) -> List[float]:
        """
        Get wavelength calibration data with input validation and state verification.
        
        Args:
            serial: Spectrometer serial number
            array_size: Number of wavelength points to read
            
        Returns:
            List of wavelength values in nanometers
            
        Raises:
            OptoskyConfigurationError: If serial number is invalid or device not ready
        """
        verified_serial = verify.verify_device_open_and_initialized(serial)
        verified_size = verify.verify_array_size(array_size)

        # Trust the DLL - no output validation
        wavelengths = Core.get_wavelength_by_serial(verified_serial, verified_size)

        # Simple type conversion, no validation
        return verify.convert_wavelength_data(wavelengths)

    @staticmethod
    def get_wavelength_range(serial: str, array_size: int = 2048) -> Tuple[float, float]:
        """
        Get wavelength range (min, max) with input validation and state verification.
        
        Args:
            serial: Spectrometer serial number
            array_size: Number of wavelength points to read
            
        Returns:
            Tuple of (min_wavelength, max_wavelength) in nanometers
            
        Raises:
            OptoskyConfigurationError: If serial number is invalid or device not ready
        """
        wavelengths = Calibration.get_wavelengths(serial, array_size)

        if not wavelengths:
            return (0.0, 0.0)  # Return safe defaults instead of raising exception

        return (min(wavelengths), max(wavelengths))

    @staticmethod
    def get_wavelength_resolution(serial: str, array_size: int = 2048) -> float:
        """
        Calculate wavelength resolution (nm/pixel) with input validation and state verification.
        
        Args:
            serial: Spectrometer serial number
            array_size: Number of wavelength points to read
            
        Returns:
            Wavelength resolution in nm/pixel
            
        Raises:
            OptoskyConfigurationError: If serial number is invalid or device not ready
        """
        wavelengths = Calibration.get_wavelengths(serial, array_size)

        if len(wavelengths) < 2:
            return 0.0  # Return safe default instead of raising exception

        # Calculate average resolution
        total_range = wavelengths[-1] - wavelengths[0]
        resolution = total_range / (len(wavelengths) - 1)

        return resolution

    @staticmethod
    def process_spectrum_data(spectrum_data: List[float], smooth_level: int = 0,
                             deduct_dark: bool = False, nonlinear_correct: bool = False,
                             shape_calibration: bool = False) -> List[float]:
        """
        Process spectrum data with input validation and type conversion.
        
        Args:
            spectrum_data: Raw spectrum data
            smooth_level: Smoothing level (0-10)
            deduct_dark: Apply dark correction
            nonlinear_correct: Apply nonlinearity correction
            shape_calibration: Apply shape calibration
            
        Returns:
            Processed spectrum data
            
        Raises:
            DataProcessingError: If processing fails or parameters are invalid
        """
        # Validate input data
        if not spectrum_data:
            raise DataProcessingError("processing", "No spectrum data provided")

        # Validate processing parameters
        verified_smooth, verified_dark, verified_nonlinear, verified_shape = verify.verify_data_processing_options(
            smooth_level, deduct_dark, nonlinear_correct, shape_calibration
        )

        # Convert spectrum data to integers (core expects int[])
        int_spectrum = [int(val) for val in spectrum_data]

        # Trust the DLL - no output validation
        processed = Core.process_data(
            int_spectrum, verified_smooth, verified_dark,
            verified_nonlinear, verified_shape
        )

        if processed is None:
            return []  # Return empty list instead of raising exception

        return processed

    @staticmethod
    def get_pixel_info() -> Tuple[int, int]:
        """
        Get pixel range information using single-mode functions.
        This should only be used when exactly one device is open.
        
        Returns:
            Tuple of (start_pixel, end_pixel)
            
        Raises:
            PixelCalibrationError: If pixel information is invalid
        """
        # Trust the DLL - no output validation
        start_pixel = Core.get_used_pixel_start()
        end_pixel = Core.get_used_pixel_end()

        # Simple validation of pixel range
        if start_pixel < 0 or end_pixel <= start_pixel:
            raise PixelCalibrationError("", end_pixel)

        return (start_pixel, end_pixel)

    @staticmethod
    def quick_spectrum(serial: str, integration_time: int,
                      array_size: int = 2048, average_count: int = 1) -> Tuple[List[float], List[float]]:
        """
        Quick spectrum acquisition - gets wavelengths and spectrum in one call.
        
        Args:
            serial: Spectrometer serial number
            integration_time: Integration time in microseconds
            array_size: Number of spectrum points to read
            average_count: Number of spectra to average
            
        Returns:
            Tuple of (wavelengths, spectrum_data)
            
        Raises:
            Various errors from get_wavelengths and acquire_spectrum
        """
        from .spectrum import Spectrum

        wavelengths = Calibration.get_wavelengths(serial, array_size)
        spectrum = Spectrum.acquire_spectrum(serial, integration_time, array_size, average_count)

        return (wavelengths, spectrum)



