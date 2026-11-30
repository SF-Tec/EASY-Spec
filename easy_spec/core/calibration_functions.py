"""
Calibration and wavelength functions for Optosky spectrometers using CFFI.
Follows Pyvium-style organization - CALIBRATION DOMAIN ONLY.
"""

from .core_base import CoreBase, ffi

# CFFI function definitions for CALIBRATION OPERATIONS ONLY
# Note: Basic types and structures are defined in constants.py
ffi.cdef("""
    // ========== WAVELENGTH & CALIBRATION FUNCTIONS ==========
    // Wavelength data
    float* getWavelength();
    float* getWavelengthBySerial(const char* serial);
    
    // Pixel information  
    int getUsedPixelStart();
    int getUsedPixelEnd();
    int getPixelCount();
    int getPixelCountBySerial(const char* serial);
    
    // ========== DATA PROCESSING FUNCTIONS ==========
    // Data processing with calibration
    float* dataProcess(int original_data[], int smoothLevel, bool isDeductDark, 
                      bool isNonlinearCorrect, bool isShapeCalibration);
""")


class CalibrationFunctions(CoreBase):
    """
    Calibration functions - wavelength, pixel info, data processing.
    """

    # ========== WAVELENGTH CALIBRATION ==========

    @staticmethod
    def get_wavelength(ccd_size: int) -> list[float] | None:
        """
        Get wavelength calibration (single spectrometer mode).
        
        Wraps C function: getWavelength() from Driver_app.h
        
        The DLL's getWavelength() function returns a fixed array of 4096 elements,
        but only the first N elements correspond to the actual CCD (Charge-Coupled Device)
        sensor pixels. Each wavelength value maps 1:1 with a pixel on the CCD sensor.
        
        CCD is an image sensor technology where light hits individual photodiodes
        (pixels) that accumulate electrical charge proportional to light intensity.
        Each pixel on the CCD sensor corresponds to a specific wavelength of light.
        
        Args:
            ccd_size: Number of valid wavelength elements to read from the returned
                     array. This corresponds to the actual CCD sensor size (number
                     of pixels). Typical values: 256, 512, 2048, 3648, etc.
                     Must be <= 4096 (DLL's fixed array size).
        
        Returns:
            List of wavelength values in nanometers, one per CCD pixel, or None if failed.
            Length will equal ccd_size parameter.
        """
        wavelength_ptr = CoreBase.get_lib().getWavelength()
        if wavelength_ptr == ffi.NULL:
            return None

        # DLL returns fixed array, take only requested elements
        return [wavelength_ptr[i] for i in range(ccd_size)]

    @staticmethod
    def get_wavelength_by_serial(serial: str, ccd_size: int) -> list[float] | None:
        """
        Get wavelength calibration by serial number.
        
        Wraps C function: getWavelengthBySerial() from Driver_app.h
        
        The DLL's getWavelengthBySerial() function returns a fixed array of 4096 elements,
        but only the first N elements correspond to the actual CCD (Charge-Coupled Device)
        sensor pixels. Each wavelength value maps 1:1 with a pixel on the CCD sensor.
        
        Args:
            serial: Spectrometer serial number
            ccd_size: Number of valid wavelength elements to read from the returned
                     array. This corresponds to the actual CCD sensor size (number
                     of pixels). Typical values: 256, 512, 2048, 3648, etc.
                     Must be <= 4096 (DLL's fixed array size).
        
        Returns:
            List of wavelength values in nanometers, one per CCD pixel, or None if failed.
            Length will equal ccd_size parameter.
        """
        serial_cstr = ffi.new("char[]", serial.encode())
        wavelength_ptr = CoreBase.get_lib().getWavelengthBySerial(serial_cstr)
        if wavelength_ptr == ffi.NULL:
            return None

        # DLL returns fixed array, take only requested elements
        return [wavelength_ptr[i] for i in range(ccd_size)]

    # ========== PIXEL INFORMATION ==========

    # Note: getPixelCount and getPixelCountBySerial are not exported from the DLL
    # These functions are declared in Driver_app.h but not implemented in Driver.dll

    @staticmethod
    def get_used_pixel_start() -> int:
        """
        Get used pixel start index (single spectrometer mode).
        
        Wraps C function: getUsedPixelStart() from Driver_app.h
        
        Returns:
            Used pixel start index
        """
        return CoreBase.get_lib().getUsedPixelStart()

    @staticmethod
    def get_used_pixel_end() -> int:
        """
        Get used pixel end index (single spectrometer mode).
        
        Wraps C function: getUsedPixelEnd() from Driver_app.h
        
        Returns:
            Used pixel end index
        """
        return CoreBase.get_lib().getUsedPixelEnd()

    # Note: getUsedPixelStartBySerial and getUsedPixelEndBySerial
    # are not in Driver_app.h, only single spectrometer versions exist

    # ========== DATA PROCESSING ==========

    @staticmethod
    def process_data(original_data: list[int], smooth_level: int = 0,
                    deduct_dark: bool = False, nonlinear_correct: bool = False,
                    shape_calibration: bool = False) -> list[float] | None:
        """
        Process spectrum data with various calibrations.
        
        Wraps C function: dataProcess() from Driver_app.h
        
        Args:
            original_data: Raw spectrum data
            smooth_level: Smoothing level
            deduct_dark: Apply dark correction
            nonlinear_correct: Apply nonlinearity correction  
            shape_calibration: Apply shape calibration
            
        Returns:
            Processed data or None if processing failed
        """
        # Convert Python list to C array
        data_array = ffi.new("int[]", original_data)

        processed_ptr = CoreBase.get_lib().dataProcess(
            data_array, smooth_level, deduct_dark,
            nonlinear_correct, shape_calibration
        )

        if processed_ptr == ffi.NULL:
            return None

        # Convert result back to Python list
        # Note: Result array size matches input array size
        return [processed_ptr[i] for i in range(len(original_data))]

    @staticmethod
    def get_pixel_count_by_serial(serial: str) -> int:
        """
        Get pixel count by serial number.
        
        Wraps C function: getPixelCountBySerial() from Driver_app.h
        """
        serial_cstr = ffi.new("char[]", serial.encode())
        return CoreBase.get_lib().getPixelCountBySerial(serial_cstr)

    # C API camelCase aliases for 1:1 mapping
    getWavelength = get_wavelength
    getWavelengthBySerial = get_wavelength_by_serial
    getUsedPixelStart = get_used_pixel_start
    getUsedPixelEnd = get_used_pixel_end
    # Note: getPixelCount and getPixelCountBySerial are not exported from the DLL
    dataProcess = process_data
    getPixelCountBySerial = get_pixel_count_by_serial
