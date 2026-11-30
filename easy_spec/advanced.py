"""
Advanced functions with input validation and type conversion.

Simple wrapper functions around core advanced functions (temperature, trigger, GPIO)
with input validation and type conversion. Trusts DLL outputs and lets hardware errors bubble up.
"""

from easy_spec.core import Core

from . import verifiers as verify


class Advanced:
    """
    Advanced functions with input validation and type conversion.
    
    Provides wrapper functions around core advanced functions with input validation.
    Trusts DLL outputs and lets hardware errors bubble up naturally.
    """

    @staticmethod
    def get_ccd_temperature(serial: str) -> float:
        """
        Get CCD temperature with input validation and state verification.
        
        Args:
            serial: Spectrometer serial number
            
        Returns:
            Temperature in degrees Celsius
            
        Raises:
            OptoskyConfigurationError: If serial number is invalid or device not ready
        """
        verified_serial = verify.verify_device_open_and_initialized(serial)

        # Trust the DLL - let hardware errors bubble up
        temp_data = Core.get_ccd_temperature_by_serial(verified_serial)

        # Simple type conversion, no validation
        return verify.parse_temperature_data(temp_data)

    @staticmethod
    def set_ccd_temperature(serial: str, temperature: int) -> bool:
        """
        Set CCD temperature with input validation and state verification.
        
        Args:
            serial: Spectrometer serial number
            temperature: Temperature in degrees Celsius
            
        Returns:
            True if successful, False otherwise
            
        Raises:
            OptoskyConfigurationError: If serial number is invalid or device not ready
        """
        verified_serial = verify.verify_device_open_and_initialized(serial)
        verified_temp = verify.verify_temperature_setting(temperature)

        # Trust the DLL - let hardware errors bubble up
        return Core.set_ccd_temperature_by_serial(verified_serial, verified_temp)

    @staticmethod
    def get_external_trigger_spectrum(serial: str, integration_time: int) -> bool:
        """
        Start external trigger spectrum acquisition with input validation and state verification.
        
        Args:
            serial: Spectrometer serial number
            integration_time: Integration time in microseconds
            
        Returns:
            True if successful, False otherwise
            
        Raises:
            OptoskyConfigurationError: If serial number is invalid or device not ready
        """
        verified_serial = verify.verify_device_open_and_initialized(serial)
        verified_time = verify.verify_trigger_integration_time(integration_time)

        # Trust the DLL - let hardware errors bubble up
        return Core.get_external_trigger_spectrum_by_serial(verified_serial, verified_time)

    @staticmethod
    def stop_external_trigger(serial: str) -> None:
        """
        Stop external trigger with input validation and state verification.
        
        Args:
            serial: Spectrometer serial number
            
        Raises:
            OptoskyConfigurationError: If serial number is invalid or device not ready
        """
        verified_serial = verify.verify_device_open_and_initialized(serial)

        # Trust the DLL - let hardware errors bubble up
        Core.stop_external_trigger_by_serial(verified_serial)

    @staticmethod
    def set_gpio_enable(serial: str, enable_data: int) -> bool:
        """
        Set GPIO enable state with input validation and state verification.
        
        Args:
            serial: Spectrometer serial number
            enable_data: GPIO enable data (bit field)
            
        Returns:
            True if successful, False otherwise
            
        Raises:
            OptoskyConfigurationError: If serial number is invalid or device not ready
        """
        verified_serial = verify.verify_device_open_and_initialized(serial)
        verified_enable = verify.verify_gpio_enable_data(enable_data)

        # Trust the DLL - let hardware errors bubble up
        return Core.set_gpio_enable_by_serial(verified_serial, verified_enable)



