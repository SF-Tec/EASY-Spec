"""
Spectrometer management functions for Optosky spectrometers using CFFI.
Follows Pyvium-style organization by functional domain.
"""

from .constants import (
    PRODUCT_INFO_BUFFER_SIZE,
)
from .core_base import CoreBase, _decode_ffi_string, ffi

# CFFI function definitions for SPECTROMETER MANAGEMENT ONLY
# Note: Basic types and structures are defined in constants.py
ffi.cdef("""
    // ========== SPECTROMETER MANAGEMENT FUNCTIONS ==========
    // Basic spectrometer operations
    bool openSpectraMeter();
    bool closeSpectraMeter();
    ErrorFlag initialize();
    
    // Multi-spectrometer operations
    void findSpectraMeters(spectrum_device_info* spectrometer_info);
    bool switchSpectraMeters(const char* serial);
    bool findSpectraMeterBySerial(const char* serial);
    bool closeAllSpectroMeter();
    bool closeSpectroMeterBySerial(const char* serial);
    bool openAllSpectroMeter();
    bool openSpectroMeterBySerial(const char* serial);
    ErrorFlag initializeBySerial(const char* serial);
    ErrorFlag initializeAll();
    
    // ========== SPECTROMETER INFORMATION FUNCTIONS ==========
    bool getProductDate(u8* dataout);
    bool getProductPN(u8* dataout);
    bool getProductSN(u8* dataout);
    bool getProductPNBySerial(const char* serial, u8* dataout);
    int getAttribute();
    int getAttributeBySerial(const char* serial);
""")


class SpectrometerFunctions(CoreBase):
    """
    Spectrometer management functions - discovery, connection, information.
    """

    # ========== SPECTROMETER DISCOVERY ==========

    @staticmethod
    def find_all_spectrometers() -> list[str]:
        """
        Find all connected Optosky spectrometers.
        
        Wraps C function: findSpectraMeters() from Driver_app.h
        
        Returns:
            List of spectrometer serial numbers
        """
        spectrometer_info = ffi.new("spectrum_device_info *")
        CoreBase.get_lib().findSpectraMeters(spectrometer_info)

        serials = []
        for i in range(spectrometer_info.length):  # type: ignore  # CFFI CData
            serial_bytes = ffi.string(spectrometer_info.descriptor[i].serial)  # type: ignore  # CFFI CData
            serial = _decode_ffi_string(serial_bytes).strip('\x00')
            if serial:
                serials.append(serial)

        return serials

    @staticmethod
    def find_spectrometer_by_serial(serial: str) -> bool:
        """
        Check if specific spectrometer exists.
        
        Wraps C function: findSpectraMeterBySerial() from Driver_app.h
        
        Args:
            serial: Spectrometer serial number
            
        Returns:
            True if spectrometer exists, False otherwise
        """
        serial_cstr = ffi.new("char[]", serial.encode())
        result = CoreBase.get_lib().findSpectraMeterBySerial(serial_cstr)
        return bool(result)

    # ========== SPECTROMETER CONNECTION ==========

    @staticmethod
    def open_spectrometer() -> bool:
        """
        Open the spectrometer (single spectrometer mode).
        
        Wraps C function: openSpectraMeter() from Driver_app.h
        
        Returns:
            True if successful, False otherwise
        """
        result = CoreBase.get_lib().openSpectraMeter()
        return bool(result)

    @staticmethod
    def close_spectrometer() -> bool:
        """
        Close the spectrometer (single spectrometer mode).
        
        Wraps C function: closeSpectraMeter() from Driver_app.h
        
        Returns:
            True if successful, False otherwise
        """
        result = CoreBase.get_lib().closeSpectraMeter()
        return bool(result)

    @staticmethod
    def open_spectrometer_by_serial(serial: str) -> bool:
        """
        Open specific spectrometer by serial number.
        
        Wraps C function: openSpectroMeterBySerial() from Driver_app.h
        
        Args:
            serial: Spectrometer serial number
            
        Returns:
            True if successful, False otherwise
        """
        serial_cstr = ffi.new("char[]", serial.encode())
        result = CoreBase.get_lib().openSpectroMeterBySerial(serial_cstr)
        return bool(result)

    @staticmethod
    def close_spectrometer_by_serial(serial: str) -> bool:
        """
        Close specific spectrometer by serial number.
        
        Wraps C function: closeSpectroMeterBySerial() from Driver_app.h
        
        Args:
            serial: Spectrometer serial number
            
        Returns:
            True if successful, False otherwise
        """
        serial_cstr = ffi.new("char[]", serial.encode())
        result = CoreBase.get_lib().closeSpectroMeterBySerial(serial_cstr)
        return bool(result)

    @staticmethod
    def open_all_spectrometers() -> bool:
        """
        Open all connected spectrometers.
        
        Wraps C function: openAllSpectroMeter() from Driver_app.h
        
        Returns:
            True if successful, False otherwise
        """
        result = CoreBase.get_lib().openAllSpectroMeter()
        return bool(result)

    @staticmethod
    def close_all_spectrometers() -> bool:
        """
        Close all connected spectrometers.
        
        Wraps C function: closeAllSpectroMeter() from Driver_app.h
        
        Returns:
            True if successful, False otherwise
        """
        result = CoreBase.get_lib().closeAllSpectroMeter()
        return bool(result)

    # ========== SPECTROMETER INITIALIZATION ==========

    @staticmethod
    def initialize() -> int:
        """
        Initialize the spectrometer (single spectrometer mode).
        
        Wraps C function: initialize() from Driver_app.h
        
        Returns:
            ErrorFlag: INIT_SUCCESS (0) on success, or error flag on failure.
                      Use constants.ERROR_CODES for interpretation.
        """
        result = CoreBase.get_lib().initialize()
        return result

    @staticmethod
    def initialize_by_serial(serial: str) -> int:
        """
        Initialize specific spectrometer by serial number.
        
        Wraps C function: initializeBySerial() from Driver_app.h
        
        Args:
            serial: Spectrometer serial number
            
        Returns:
            ErrorFlag: INIT_SUCCESS (0) on success, or error flag on failure.
                      Use constants.ERROR_CODES for interpretation.
        """
        serial_cstr = ffi.new("char[]", serial.encode())
        result = CoreBase.get_lib().initializeBySerial(serial_cstr)
        return result

    @staticmethod
    def initialize_all() -> int:
        """
        Initialize all connected spectrometers.
        
        Wraps C function: initializeAll() from Driver_app.h
        
        Returns:
            ErrorFlag: INIT_SUCCESS (0) on success, or error flag on failure.
                      Use constants.ERROR_CODES for interpretation.
        """
        result = CoreBase.get_lib().initializeAll()
        return result

    @staticmethod
    def switch_to_spectrometer(serial: str) -> bool:
        """
        Switch active spectrometer to specified serial number.
        
        Wraps C function: switchSpectraMeters() from Driver_app.h
        
        Args:
            serial: Spectrometer serial number
            
        Returns:
            True if successful, False otherwise
        """
        serial_cstr = ffi.new("char[]", serial.encode())
        result = CoreBase.get_lib().switchSpectraMeters(serial_cstr)
        return bool(result)

    # ========== SPECTROMETER INFORMATION ==========

    @staticmethod
    def get_product_name() -> str | None:
        """
        Get product name (single spectrometer mode).
        
        Wraps C function: getProductPN() from Driver_app.h
        
        Returns:
            Product name string or None if failed
        """
        dataout = ffi.new("u8[]", PRODUCT_INFO_BUFFER_SIZE)
        result = CoreBase.get_lib().getProductPN(dataout)

        if result:
            name_bytes = ffi.string(dataout)
            return _decode_ffi_string(name_bytes).strip('\x00')
        return None

    @staticmethod
    def get_product_name_by_serial(serial: str) -> str | None:
        """
        Get product name by serial number.
        
        Wraps C function: getProductPNBySerial() from Driver_app.h
        
        Args:
            serial: Spectrometer serial number
            
        Returns:
            Product name string or None if failed
        """
        serial_cstr = ffi.new("char[]", serial.encode())
        dataout = ffi.new("u8[]", PRODUCT_INFO_BUFFER_SIZE)
        result = CoreBase.get_lib().getProductPNBySerial(serial_cstr, dataout)

        if result:
            name_bytes = ffi.string(dataout)
            return _decode_ffi_string(name_bytes).strip('\x00')
        return None

    @staticmethod
    def get_product_date() -> str | None:
        """
        Get product manufacturing date (single spectrometer mode).
        
        Wraps C function: getProductDate() from Driver_app.h
        
        Returns:
            Manufacturing date string or None if failed
        """
        dataout = ffi.new("u8[]", PRODUCT_INFO_BUFFER_SIZE)
        result = CoreBase.get_lib().getProductDate(dataout)

        if result:
            date_bytes = ffi.string(dataout)
            return _decode_ffi_string(date_bytes).strip('\x00')
        return None

    @staticmethod
    def get_product_serial() -> str | None:
        """
        Get product serial number (single spectrometer mode).
        
        Wraps C function: getProductSN() from Driver_app.h
        
        Returns:
            Product serial number string or None if failed
        """
        dataout = ffi.new("u8[]", PRODUCT_INFO_BUFFER_SIZE)
        result = CoreBase.get_lib().getProductSN(dataout)

        if result:
            serial_bytes = ffi.string(dataout)
            return _decode_ffi_string(serial_bytes).strip('\x00')
        return None

    @staticmethod
    def get_spectrometer_attributes() -> int:
        """
        Get spectrometer attributes (single spectrometer mode).
        
        Wraps C function: getAttribute() from Driver_app.h
        
        Returns:
            Spectrometer attributes as integer
        """
        attributes = CoreBase.get_lib().getAttribute()
        return attributes

    @staticmethod
    def get_spectrometer_attributes_by_serial(serial: str) -> int:
        """
        Get spectrometer attributes by serial number.
        
        Wraps C function: getAttributeBySerial() from Driver_app.h
        
        Args:
            serial: Spectrometer serial number
            
        Returns:
            Spectrometer attributes as integer
        """
        serial_cstr = ffi.new("char[]", serial.encode())
        attributes = CoreBase.get_lib().getAttributeBySerial(serial_cstr)
        return attributes

    # C API camelCase aliases for 1:1 mapping
    openSpectraMeter = open_spectrometer
    closeSpectraMeter = close_spectrometer
    initialize = initialize
    findSpectraMeters = find_all_spectrometers
    switchSpectraMeters = switch_to_spectrometer
    findSpectraMeterBySerial = find_spectrometer_by_serial
    closeAllSpectroMeter = close_all_spectrometers
    closeSpectroMeterBySerial = close_spectrometer_by_serial
    openAllSpectroMeter = open_all_spectrometers
    openSpectroMeterBySerial = open_spectrometer_by_serial
    initializeBySerial = initialize_by_serial
    initializeAll = initialize_all
    getProductDate = get_product_date
    getProductPN = get_product_name
    getProductSN = get_product_serial
    getProductPNBySerial = get_product_name_by_serial
    getAttribute = get_spectrometer_attributes
    getAttributeBySerial = get_spectrometer_attributes_by_serial
