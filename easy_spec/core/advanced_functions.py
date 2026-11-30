"""
Advanced functions for Optosky spectrometers using CFFI.
Follows Pyvium-style organization - ADVANCED FEATURES DOMAIN.
"""

from .core_base import CoreBase, ffi, _decode_ffi_string
from .constants import PRODUCT_INFO_BUFFER_SIZE

# CFFI function definitions for ADVANCED OPERATIONS ONLY
# Note: Basic types and structures are defined in constants.py
ffi.cdef("""
    // ========== TEMPERATURE CONTROL FUNCTIONS ==========
    bool getCCDTecTemperature(u8* dataout);
    bool setCCDTecTemperature(int CCD_Temp);
    bool getCCDTecTEMPBySerial(const char* serial, u8* dataout);
    bool setCCDTecTEMPBySerial(const char* serial, int num);
    
    // ========== EXTERNAL TRIGGER FUNCTIONS ==========
    bool getExtTrigSpectrum(int integrationtimeMicros);
    void stopexttrig();
    bool getExtTrigSpectrumBySerial(const char* serial, int integrationTime);
    void stopExtTrigBySerial(const char* serial);
    
    // ========== GPIO CONTROL FUNCTIONS ==========
    bool setGPIOEnableBySerial(const char* serial, int enabledata);
""")


class AdvancedFunctions(CoreBase):
    """
    Advanced functions - temperature, external trigger, GPIO control.
    """

    # ========== TEMPERATURE CONTROL ==========

    @staticmethod
    def get_ccd_temperature() -> str | None:
        """
        Get CCD TEC temperature (single spectrometer mode).
        
        Wraps C function: getCCDTecTemperature() from Driver_app.h
        
        Returns:
            Temperature string or None if failed
        """
        dataout = ffi.new("u8[]", PRODUCT_INFO_BUFFER_SIZE)
        result = CoreBase.get_lib().getCCDTecTemperature(dataout)

        if result:
            temp_bytes = ffi.string(dataout)
            return _decode_ffi_string(temp_bytes).strip('\x00')
        return None

    @staticmethod
    def set_ccd_temperature(temperature: int) -> bool:
        """
        Set CCD TEC temperature (single spectrometer mode).
        
        Wraps C function: setCCDTecTemperature() from Driver_app.h
        
        Args:
            temperature: Temperature value to set
            
        Returns:
            True if successful, False otherwise
        """
        return CoreBase.get_lib().setCCDTecTemperature(temperature)

    @staticmethod
    def get_ccd_temperature_by_serial(serial: str) -> str | None:
        """
        Get CCD TEC temperature by serial number.
        
        Wraps C function: getCCDTecTEMPBySerial() from Driver_app.h
        
        Args:
            serial: Spectrometer serial number
            
        Returns:
            Temperature string or None if failed
        """
        serial_cstr = ffi.new("char[]", serial.encode())
        dataout = ffi.new("u8[]", PRODUCT_INFO_BUFFER_SIZE)
        result = CoreBase.get_lib().getCCDTecTEMPBySerial(serial_cstr, dataout)

        if result:
            temp_bytes = ffi.string(dataout)
            return _decode_ffi_string(temp_bytes).strip('\x00')
        return None

    @staticmethod
    def set_ccd_temperature_by_serial(serial: str, temperature: int) -> bool:
        """
        Set CCD TEC temperature by serial number.
        
        Wraps C function: setCCDTecTEMPBySerial() from Driver_app.h
        
        Args:
            serial: Spectrometer serial number
            temperature: Temperature value to set
            
        Returns:
            True if successful, False otherwise
        """
        serial_cstr = ffi.new("char[]", serial.encode())
        return CoreBase.get_lib().setCCDTecTEMPBySerial(serial_cstr, temperature)

    # ========== EXTERNAL TRIGGER ==========

    @staticmethod
    def get_external_trigger_spectrum(integration_time: int) -> bool:
        """
        Start external trigger spectrum acquisition (single spectrometer mode).
        
        Wraps C function: getExtTrigSpectrum() from Driver_app.h
        
        Args:
            integration_time: Integration time in microseconds
            
        Returns:
            True if successful, False otherwise
        """
        return CoreBase.get_lib().getExtTrigSpectrum(integration_time)

    @staticmethod
    def stop_external_trigger() -> None:
        """
        Stop external trigger (single spectrometer mode).
        
        Wraps C function: stopexttrig() from Driver_app.h
        """
        CoreBase.get_lib().stopexttrig()

    @staticmethod
    def get_external_trigger_spectrum_by_serial(serial: str, integration_time: int) -> bool:
        """
        Start external trigger spectrum acquisition by serial number.
        
        Wraps C function: getExtTrigSpectrumBySerial() from Driver_app.h
        
        Args:
            serial: Spectrometer serial number
            integration_time: Integration time in microseconds
            
        Returns:
            True if successful, False otherwise
        """
        serial_cstr = ffi.new("char[]", serial.encode())
        return CoreBase.get_lib().getExtTrigSpectrumBySerial(serial_cstr, integration_time)

    @staticmethod
    def stop_external_trigger_by_serial(serial: str) -> None:
        """
        Stop external trigger by serial number.
        
        Wraps C function: stopExtTrigBySerial() from Driver_app.h
        
        Args:
            serial: Spectrometer serial number
        """
        serial_cstr = ffi.new("char[]", serial.encode())
        CoreBase.get_lib().stopExtTrigBySerial(serial_cstr)

    # ========== GPIO CONTROL ==========

    @staticmethod
    def set_gpio_enable_by_serial(serial: str, enable_data: int) -> bool:
        """
        Set GPIO enable state by serial number.
        
        Wraps C function: setGPIOEnableBySerial() from Driver_app.h
        
        Args:
            serial: Spectrometer serial number
            enable_data: GPIO enable data
            
        Returns:
            True if successful, False otherwise
        """
        serial_cstr = ffi.new("char[]", serial.encode())
        return CoreBase.get_lib().setGPIOEnableBySerial(serial_cstr, enable_data)

    # C API camelCase aliases for 1:1 mapping
    getCCDTecTemperature = get_ccd_temperature
    setCCDTecTemperature = set_ccd_temperature
    getCCDTecTEMPBySerial = get_ccd_temperature_by_serial
    setCCDTecTEMPBySerial = set_ccd_temperature_by_serial
    getExtTrigSpectrum = get_external_trigger_spectrum
    stopexttrig = stop_external_trigger
    getExtTrigSpectrumBySerial = get_external_trigger_spectrum_by_serial
    stopExtTrigBySerial = stop_external_trigger_by_serial
    setGPIOEnableBySerial = set_gpio_enable_by_serial
