"""
Spectrum acquisition functions for Optosky spectrometers using CFFI.
Follows Pyvium-style organization - SPECTRUM DOMAIN ONLY.
"""

from .constants import MAX_SPECTRUM_SIZE, SPECTRUMDATA_VALID
from .core_base import CoreBase, ffi

# CFFI function definitions for SPECTRUM OPERATIONS ONLY
# Note: Basic types and structures are defined in constants.py
ffi.cdef("""
    // ========== SPECTRUM ACQUISITION FUNCTIONS ==========
    // Basic spectrum operations (single spectrometer)
    bool getSpectrum(int integrationtimeMicros);
    bool getDarkSpectrum(int integrationtimeMicros);
    Spectrum ReadSpectrum();
    int getSpectrumDataReadyFlag();
    bool setAverage(int num);
    
    // BySerial spectrum operations (multi-spectrometer)
    bool getSpectrumBySerial(const char* serial, int integrationtimeMicros);
    Spectrum readSpectrumBySerial(const char* serial);
    int getSpectrumDataReadyFlagBySerial(const char* serial);
    bool clearSpectrumDataReadyFlagBySerial(const char* serial);
    bool getDarkSpectrumBySerial(const char* serial, int integrationtimeMicros);
    bool setAverageBySerial(const char* serial, int num);
    
    // ========== INTEGRATION TIME FUNCTIONS ==========
    // Basic integration time (single spectrometer)
    bool setIntegrationTime(int timeMicros);
    int getActualIntegrationTime();
    int getIntegrationTimeMaximum();
    int getIntegrationTimeMinimum();
    
    // BySerial integration time (multi-spectrometer)
    bool setIntegrationTimeBySerial(const char* serial, int timeMicros);
    int getActualIntegrationTimeBySerial(const char* serial);
    int getIntegrationTimeMaximumBySerial(const char* serial);
    int getIntegrationTimeMinimumBySerial(const char* serial);
""")


class SpectrumFunctions(CoreBase):
    """
    Spectrum acquisition functions - acquisition, timing, averaging.
    """

    # ========== SPECTRUM ACQUISITION ==========

    @staticmethod
    def get_spectrum(integration_time: int) -> bool:
        """
        Start spectrum acquisition (single spectrometer mode).
        
        Wraps C function: getSpectrum() from Driver_app.h
        
        Args:
            integration_time: Integration time in microseconds
            
        Returns:
            True if successful, False otherwise
        """
        return CoreBase.get_lib().getSpectrum(integration_time)

    @staticmethod
    def get_spectrum_by_serial(serial: str, integration_time: int) -> bool:
        """
        Start spectrum acquisition by serial number.
        
        Wraps C function: getSpectrumBySerial() from Driver_app.h
        
        Args:
            serial: Spectrometer serial number
            integration_time: Integration time in microseconds
            
        Returns:
            True if successful, False otherwise
        """
        serial_cstr = ffi.new("char[]", serial.encode())
        return CoreBase.get_lib().getSpectrumBySerial(serial_cstr, integration_time)

    @staticmethod
    def read_spectrum(array_size = MAX_SPECTRUM_SIZE) -> list[int] | None:
        """
        Read spectrum data.
        
        Wraps C function: ReadSpectrum() from Driver_app.h
        
        Args:
            array_size: Number of spectrum elements to read (sensor size)
                       DLL returns fixed buffer but only first N are valid
        
        Returns:
            List of spectrum intensity values or None if failed
        """
        spectrum = CoreBase.get_lib().ReadSpectrum()

        # Check valid_flag before processing data
        if spectrum.valid_flag != SPECTRUMDATA_VALID:
            return None

        # Use the requested array_size since Spectrum doesn't have a length field
        # The array size is determined by the CCD size parameter
        return [spectrum.array[i] for i in range(array_size)]

    @staticmethod
    def read_spectrum_by_serial(serial_number: str, array_size: int) -> list[int] | None:
        """
        Read spectrum data by serial number.
        
        Wraps C function: readSpectrumBySerial() from Driver_app.h
        
        Args:
            serial_number: Device serial number
            array_size: Size of spectrum array
            
        Returns:
            List[int]: Spectrum data or None if failed
        """
        try:
            serial_cstr = ffi.new("char[]", serial_number.encode())

            # Call the function and get the spectrum struct directly (like original)
            spectrum = CoreBase.get_lib().readSpectrumBySerial(serial_cstr)

            print(f"Spectrum valid flag: {spectrum.valid_flag}")

            # Check valid_flag before processing data (as in original)
            if spectrum.valid_flag == SPECTRUMDATA_VALID and array_size is not None:
                spectrum_data = [spectrum.array[i] for i in range(array_size)]
                print(f"Spectrum read for {serial_number}: {array_size} pixels")

                return spectrum_data
            else:
                print(f"ERROR: Invalid spectrum data for {serial_number} (flag: {spectrum.valid_flag})")
                return None

        except Exception as e:
            print(f"ERROR: Cannot read spectrum for {serial_number} - {e}")
            return None

    # ========== DARK SPECTRUM ==========

    @staticmethod
    def get_dark_spectrum(integration_time: int) -> bool:
        """
        Start dark spectrum acquisition (single spectrometer mode).
        
        Wraps C function: getDarkSpectrum() from Driver_app.h
        
        Args:
            integration_time: Integration time in microseconds
            
        Returns:
            True if successful, False otherwise
        """
        return CoreBase.get_lib().getDarkSpectrum(integration_time)

    @staticmethod
    def get_dark_spectrum_by_serial(serial: str, integration_time: int) -> bool:
        """
        Start dark spectrum acquisition by serial number.
        
        Wraps C function: getDarkSpectrumBySerial() from Driver_app.h
        
        Args:
            serial: Spectrometer serial number
            integration_time: Integration time in microseconds
            
        Returns:
            True if successful, False otherwise
        """
        serial_cstr = ffi.new("char[]", serial.encode())
        return CoreBase.get_lib().getDarkSpectrumBySerial(serial_cstr, integration_time)

    # ========== SPECTRUM STATUS ==========

    @staticmethod
    def get_spectrum_ready_flag() -> int:
        """
        Check if spectrum data is ready (single spectrometer mode).
        
        Wraps C function: getSpectrumDataReadyFlag() from Driver_app.h
        
        Returns:
            Spectrum ready flag value
        """
        return CoreBase.get_lib().getSpectrumDataReadyFlag()

    @staticmethod
    def get_spectrum_ready_flag_by_serial(serial: str) -> int:
        """
        Check if spectrum data is ready by serial number.
        
        Wraps C function: getSpectrumDataReadyFlagBySerial() from Driver_app.h
        
        Args:
            serial: Spectrometer serial number
            
        Returns:
            Spectrum ready flag value
        """
        serial_cstr = ffi.new("char[]", serial.encode())
        return CoreBase.get_lib().getSpectrumDataReadyFlagBySerial(serial_cstr)

    @staticmethod
    def clear_spectrum_ready_flag_by_serial(serial: str) -> bool:
        """
        Clear spectrum ready flag by serial number.
        
        Wraps C function: clearSpectrumDataReadyFlagBySerial() from Driver_app.h
        
        Args:
            serial: Spectrometer serial number
            
        Returns:
            True if successful, False otherwise
        """
        serial_cstr = ffi.new("char[]", serial.encode())
        return CoreBase.get_lib().clearSpectrumDataReadyFlagBySerial(serial_cstr)

    # ========== AVERAGING ==========

    @staticmethod
    def set_averaging(count: int) -> bool:
        """
        Set averaging count (single spectrometer mode).
        
        Wraps C function: setAverage() from Driver_app.h
        
        Args:
            count: Number of spectra to average
            
        Returns:
            True if successful, False otherwise
        """
        return CoreBase.get_lib().setAverage(count)

    @staticmethod
    def set_average_by_serial(serial_number: str, count: int) -> bool:
        """
        Set the number of spectra to average for specific device (PLACEHOLDER - NON-FUNCTIONAL).
        
        Wraps C function: setAverageBySerial() from Driver_app.h
        
        Args:
            serial_number: Serial number of the device
            count: Number of spectra to average (ignored)
            
        Returns:
            bool: Always False - Function not functional on this spectrometer model
        """
        try:
            serial_cstr = ffi.new("char[]", serial_number.encode())
            result = CoreBase.get_lib().setAverageBySerial(serial_cstr, count)
            print(f"set_average_by_serial({serial_number}, {count}): {result}")
            return result
        except OSError:
            print(f"set_average_by_serial({serial_number}, {count}): Error - Function not supported")
            return False

    # ========== INTEGRATION TIME ==========

    @staticmethod
    def set_integration_time(time_micros: int) -> bool:
        """
        Set integration time (single spectrometer mode).
        
        Wraps C function: setIntegrationTime() from Driver_app.h
        
        Args:
            time_micros: Integration time in microseconds
            
        Returns:
            True if successful, False otherwise
        """
        return CoreBase.get_lib().setIntegrationTime(time_micros)

    @staticmethod
    def set_integration_time_by_serial(serial: str, time_micros: int) -> bool:
        """
        Set integration time by serial number.
        
        Wraps C function: setIntegrationTimeBySerial() from Driver_app.h
        
        Args:
            serial: Spectrometer serial number
            time_micros: Integration time in microseconds
            
        Returns:
            True if successful, False otherwise
        """
        serial_cstr = ffi.new("char[]", serial.encode())
        return CoreBase.get_lib().setIntegrationTimeBySerial(serial_cstr, time_micros)

    @staticmethod
    def get_actual_integration_time() -> int:
        """
        Get current integration time (single spectrometer mode).
        
        Wraps C function: getActualIntegrationTime() from Driver_app.h
        
        Returns:
            Current integration time in microseconds
        """
        return CoreBase.get_lib().getActualIntegrationTime()

    @staticmethod
    def get_actual_integration_time_by_serial(serial: str) -> int:
        """
        Get current integration time by serial number.
        
        Wraps C function: getActualIntegrationTimeBySerial() from Driver_app.h
        
        Args:
            serial: Spectrometer serial number
            
        Returns:
            Current integration time in microseconds
        """
        serial_cstr = ffi.new("char[]", serial.encode())
        return CoreBase.get_lib().getActualIntegrationTimeBySerial(serial_cstr)

    @staticmethod
    def get_integration_time_minimum() -> int:
        """
        Get minimum integration time (single spectrometer mode).
        
        Wraps C function: getIntegrationTimeMinimum() from Driver_app.h
        
        Returns:
            Minimum integration time in microseconds
        """
        return CoreBase.get_lib().getIntegrationTimeMinimum()

    @staticmethod
    def get_integration_time_maximum() -> int:
        """
        Get maximum integration time (single spectrometer mode).
        
        Wraps C function: getIntegrationTimeMaximum() from Driver_app.h
        
        Returns:
            Maximum integration time in microseconds
        """
        return CoreBase.get_lib().getIntegrationTimeMaximum()

    @staticmethod
    def get_integration_time_minimum_by_serial(serial: str) -> int:
        """
        Get minimum integration time by serial number.
        
        Wraps C function: getIntegrationTimeMinimumBySerial() from Driver_app.h
        
        Args:
            serial: Spectrometer serial number
            
        Returns:
            Minimum integration time in microseconds
        """
        serial_cstr = ffi.new("char[]", serial.encode())
        return CoreBase.get_lib().getIntegrationTimeMinimumBySerial(serial_cstr)

    @staticmethod
    def get_integration_time_maximum_by_serial(serial: str) -> int:
        """
        Get maximum integration time by serial number.
        
        Wraps C function: getIntegrationTimeMaximumBySerial() from Driver_app.h
        
        Args:
            serial: Spectrometer serial number
            
        Returns:
            Maximum integration time in microseconds
        """
        serial_cstr = ffi.new("char[]", serial.encode())
        return CoreBase.get_lib().getIntegrationTimeMaximumBySerial(serial_cstr)

    # C API camelCase aliases for 1:1 mapping
    getSpectrum = get_spectrum
    getDarkSpectrum = get_dark_spectrum
    ReadSpectrum = read_spectrum
    getSpectrumDataReadyFlag = get_spectrum_ready_flag
    setAverage = set_averaging
    setAverageBySerial = set_average_by_serial
    getSpectrumBySerial = get_spectrum_by_serial
    readSpectrumBySerial = read_spectrum_by_serial
    getSpectrumDataReadyFlagBySerial = get_spectrum_ready_flag_by_serial
    clearSpectrumDataReadyFlagBySerial = clear_spectrum_ready_flag_by_serial
    getDarkSpectrumBySerial = get_dark_spectrum_by_serial
    setIntegrationTime = set_integration_time
    getActualIntegrationTime = get_actual_integration_time
    getIntegrationTimeMaximum = get_integration_time_maximum
    getIntegrationTimeMinimum = get_integration_time_minimum
    setIntegrationTimeBySerial = set_integration_time_by_serial
    getActualIntegrationTimeBySerial = get_actual_integration_time_by_serial
    getIntegrationTimeMaximumBySerial = get_integration_time_maximum_by_serial
    getIntegrationTimeMinimumBySerial = get_integration_time_minimum_by_serial
