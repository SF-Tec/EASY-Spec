"""
Spectrometer management functions with input validation and type conversion.

Simple wrapper functions around core spectrometer functions with input validation
and type conversion. Trusts DLL outputs and lets hardware errors bubble up.
"""

from collections.abc import Generator
from contextlib import contextmanager
from typing import Any, Dict

from easy_spec.core import Core
from easy_spec.errors import (
    SpectrometerNotFoundError,
)

from . import verifiers as verify


@contextmanager
def managed_spectrometer(serial: str) -> Generator[None, None, None]:
    """
    Context manager for managed spectrometer operations.
    
    Automatically opens and closes spectrometer, ensuring proper cleanup.
    
    Args:
        serial: Spectrometer serial number
        
    Yields:
        None
        
    Raises:
        Any hardware errors from the DLL
    """
    try:
        Spectrometer.open_spectrometer(serial)
        yield
    finally:
        try:
            Spectrometer.close_spectrometer(serial)
        except Exception:
            # Let hardware errors bubble up
            pass


class Spectrometer:
    """
    Spectrometer management functions with input validation and type conversion.
    
    Provides wrapper functions around core spectrometer functions with input validation.
    Trusts DLL outputs and lets hardware errors bubble up naturally.
    """

    @staticmethod
    def discover_spectrometers() -> list[str]:
        """
        Discover all connected spectrometers with input validation.
        
        Returns:
            List of spectrometer serial numbers
            
        Raises:
            SpectrometerNotFoundError: If no spectrometers found
        """
        # Trust the DLL - let hardware errors bubble up
        devices = Core.find_all_spectrometers()

        if not devices:
            raise SpectrometerNotFoundError()

        # Validate each serial number
        verified_devices = []
        for serial in devices:
            verified_serial = verify.verify_serial_number(serial)
            verified_devices.append(verified_serial)

        return verified_devices

    @staticmethod
    def open_spectrometer(serial: str) -> None:
        """
        Open spectrometer with input validation and state verification.
        
        Args:
            serial: Spectrometer serial number
            
        Raises:
            OptoskyConfigurationError: If serial number is invalid or device not found
        """
        verified_serial = verify.verify_device_exists(serial)

        # Trust the DLL - let hardware errors bubble up
        Core.open_spectrometer_by_serial(verified_serial)

    @staticmethod
    def close_spectrometer(serial: str) -> None:
        """
        Close spectrometer with input validation and state verification.
        
        Args:
            serial: Spectrometer serial number
            
        Raises:
            OptoskyConfigurationError: If serial number is invalid or device not found
        """
        verified_serial = verify.verify_device_exists(serial)

        # Trust the DLL - let hardware errors bubble up
        Core.close_spectrometer_by_serial(verified_serial)

    @staticmethod
    def initialize_spectrometer(serial: str) -> None:
        """
        Initialize spectrometer with input validation and state verification.
        
        Args:
            serial: Spectrometer serial number
            
        Raises:
            OptoskyConfigurationError: If serial number is invalid or device not found
        """
        verified_serial = verify.verify_device_exists(serial)

        # Trust the DLL - let hardware errors bubble up
        Core.initialize_by_serial(verified_serial)

    @staticmethod
    def get_device_info(serial: str) -> Dict[str, Any]:
        """
        Get comprehensive device information with input validation and state verification.

        ⚠️ IMPORTANT: For accurate results, the device should be open and initialized.
        Integration time limits especially require the device to be initialized.
        If the device is not initialized, some values may return as None.

        Args:
            serial: Spectrometer serial number

        Returns:
            Dictionary containing device information:
                - product_name: Device product name (str or "Unknown")
                - attributes: Device attributes (int)
                - integration_time_limits: Tuple of (min, max) in microseconds or None

        Raises:
            OptoskyConfigurationError: If serial number is invalid or device not found
            SpectrometerNotFoundError: If device not found
        """
        verified_serial = verify.verify_device_exists(serial)

        # Get basic device info
        info: Dict[str, Any] = {}

        # Product information (by-serial functions)
        product_name = Core.get_product_name_by_serial(verified_serial)
        info['product_name'] = verify.clean_product_name(product_name)

        # Attributes
        attributes = Core.get_spectrometer_attributes_by_serial(verified_serial)
        # Validate attributes (should be non-negative for valid data)
        if attributes < 0:
            # Invalid/uninitialized - use 0 as default
            info['attributes'] = 0
        else:
            info['attributes'] = attributes

        # Integration time limits - REQUIRES OPEN AND INITIALIZED DEVICE
        # These functions return -1 if device is not properly initialized
        try:
            min_time = Core.get_integration_time_minimum_by_serial(verified_serial)
            max_time = Core.get_integration_time_maximum_by_serial(verified_serial)

            # Validate: both should be non-negative and max >= min
            if min_time >= 0 and max_time >= 0 and max_time >= min_time:
                info['integration_time_limits'] = (min_time, max_time)
            else:
                # Invalid data (device likely not initialized) - set to None
                info['integration_time_limits'] = None
        except Exception:
            # If any error occurs, integration time limits are unavailable
            info['integration_time_limits'] = None

        return info

    @staticmethod
    def get_device_info_single_mode() -> Dict[str, Any]:
        """
        Get device information using single-mode functions.
        This should only be used when exactly one device is open.
        
        ⚠️ WARNING: This function may cause kernel crashes due to DLL issues
        with single-mode functions. Use get_device_info() instead for safe operation.
        
        Returns:
            Dictionary containing device information
        """
        # Get basic device info
        info: Dict[str, Any] = {}

        # Product information (single-mode functions) - with extra safety
        try:
            product_serial = Core.get_product_serial()
            if product_serial is not None:
                info['product_serial'] = verify.clean_product_name(product_serial)
            else:
                info['product_serial'] = None
        except Exception as e:
            print(f"Warning: Could not get product serial: {e}")
            info['product_serial'] = None

        try:
            product_date = Core.get_product_date()
            if product_date is not None:
                info['product_date'] = verify.clean_product_name(product_date)
            else:
                info['product_date'] = None
        except Exception as e:
            print(f"Warning: Could not get product date: {e}")
            info['product_date'] = None

        # Pixel information (single mode only) - with extra safety
        try:
            start_pixel = Core.get_used_pixel_start()
            end_pixel = Core.get_used_pixel_end()

            # Simple validation of pixel values
            if (isinstance(start_pixel, (int, float)) and
                isinstance(end_pixel, (int, float)) and
                start_pixel >= 0 and end_pixel > start_pixel):

                info['pixel_range'] = (int(start_pixel), int(end_pixel))
                info['effective_pixels'] = int(end_pixel - start_pixel + 1)
            else:
                info['pixel_range'] = None
                info['effective_pixels'] = None
        except Exception as e:
            print(f"Warning: Could not get pixel information: {e}")
            info['pixel_range'] = None
            info['effective_pixels'] = None

        return info

    @staticmethod
    def quick_device_info(serial: str) -> Dict[str, Any]:
        """
        Quick device info - gets basic device information.

        ⚠️ IMPORTANT: For complete and accurate information, the device should be
        open and initialized before calling this function. Integration time limits
        especially require device initialization.

        For guaranteed accurate results, use this pattern:
            with managed_spectrometer(serial):
                Spectrometer.initialize_spectrometer(serial)
                info = Spectrometer.quick_device_info(serial)

        Args:
            serial: Spectrometer serial number

        Returns:
            Dictionary containing device information (some fields may be None if
            device is not initialized)

        Raises:
            OptoskyConfigurationError: If serial number is invalid
        """
        # Use by-serial functions (require device to be open/initialized for full data)
        return Spectrometer.get_device_info(serial)

    @staticmethod
    def quick_device_info_full(serial: str) -> Dict[str, Any]:
        """
        Get comprehensive device information with automatic device management.

        This function automatically opens, initializes, and closes the device,
        ensuring accurate retrieval of all device parameters including integration
        time limits, wavelength information, and temperature (if available).

        This is the recommended function for getting complete device information
        in standalone operations.

        Args:
            serial: Spectrometer serial number

        Returns:
            Dictionary containing comprehensive device information:
                - product_name: Device product name
                - attributes: Device attributes
                - integration_time_limits: Tuple of (min, max) in microseconds
                - wavelength_count: Number of wavelength points (if available)
                - wavelength_range: Tuple of (min, max) wavelength in nm (if available)
                - ccd_temperature: Current CCD temperature in Celsius (if available)

        Raises:
            OptoskyConfigurationError: If serial number is invalid

        Example:
            >>> info = Spectrometer.quick_device_info_full("ATP2048L-USB")
            >>> print(f"Integration range: {info['integration_time_limits']}")
        """
        try:
            # Use context manager for automatic cleanup
            with managed_spectrometer(serial):
                # Initialize device
                Spectrometer.initialize_spectrometer(serial)

                # Get by-serial info (this is safe and working)
                by_serial_info = Spectrometer.get_device_info(serial)

                # Add additional by-serial information that might be useful
                additional_info: Dict[str, Any] = {}

                # Try to get wavelength info (by-serial function)
                try:
                    from .calibration import Calibration
                    wavelengths = Calibration.get_wavelengths(serial)
                    if wavelengths:
                        additional_info['wavelength_count'] = len(wavelengths)
                        additional_info['wavelength_range'] = (float(min(wavelengths)), float(max(wavelengths)))
                except Exception as e:
                    print(f"Warning: Could not get wavelength info: {e}")

                # Try to get temperature info (by-serial function)
                try:
                    from .advanced import Advanced
                    temp = Advanced.get_ccd_temperature(serial)
                    additional_info['ccd_temperature'] = float(temp)
                except Exception as e:
                    print(f"Warning: Could not get temperature info: {e}")

                # Combine all by-serial info
                combined_info = {**by_serial_info, **additional_info}

                return combined_info

        except Exception as e:
            # Context manager handles cleanup automatically
            raise e



