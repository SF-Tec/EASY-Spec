"""
Test suite for verifying 1:1 mapping between Python core module and C API.

This test suite ensures that all functions in Driver_app.h are properly wrapped
and that the Python API maintains fidelity to the C API.
"""

import os
import sys
import unittest

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from easy_spec.core import Core
from easy_spec.core.constants import *


class TestCore1To1Mapping(unittest.TestCase):
    """Test that core module provides 1:1 mapping to C API."""

    def setUp(self):
        """Set up test fixtures."""
        self.core = Core()

    def test_constants_exist(self):
        """Test that all C constants are exposed as Python constants."""
        # Error flags
        self.assertEqual(INIT_SUCCESS, 0)
        self.assertEqual(THREAD_ERRORFLAG, 0x01)
        self.assertEqual(GAIT_ERRORFLAG, 0x02)
        self.assertEqual(RSCFS_ERRORFLAG, 0x04)
        self.assertEqual(RLCFS_ERRORFLAG, 0x08)
        self.assertEqual(RWCFS_ERRORFLAG, 0x10)
        self.assertEqual(RDCFS_ERRORFLAG, 0x20)

        # Spectrum data flags
        self.assertEqual(SPECTRUMDATA_READY, 1)
        self.assertEqual(SPECTRUMDATA_VALID, 1)
        self.assertEqual(SPECTRUMDATA_INVALID, 0)

        # Message constants
        self.assertEqual(ON_SPECTRUM_MSG_BASE, 0x700)
        self.assertEqual(ON_SPECTRUM_RECEIVEDATA, 0x700)

        # Array sizes
        self.assertEqual(MAX_SPECTRUM_SIZE, 4096)
        self.assertEqual(PRODUCT_INFO_BUFFER_SIZE, 64)
        self.assertEqual(SERIAL_BUFFER_SIZE, 32)

    def test_error_code_helpers(self):
        """Test error code helper functions."""
        # Test get_error_name
        self.assertEqual(get_error_name(INIT_SUCCESS), "INIT_SUCCESS")
        self.assertEqual(get_error_name(THREAD_ERRORFLAG), "THREAD_ERRORFLAG")
        self.assertEqual(get_error_name(999), "UNKNOWN_ERROR_999")

        # Test get_spectrum_status_name
        self.assertEqual(get_spectrum_status_name(SPECTRUMDATA_VALID), "SPECTRUMDATA_VALID")
        self.assertEqual(get_spectrum_status_name(SPECTRUMDATA_INVALID), "SPECTRUMDATA_INVALID")
        self.assertEqual(get_spectrum_status_name(999), "UNKNOWN_STATUS_999")

        # Test boolean helpers
        self.assertTrue(is_init_success(INIT_SUCCESS))
        self.assertFalse(is_init_success(THREAD_ERRORFLAG))

        self.assertTrue(is_spectrum_valid(SPECTRUMDATA_VALID))
        self.assertFalse(is_spectrum_valid(SPECTRUMDATA_INVALID))

        self.assertTrue(is_spectrum_ready(SPECTRUMDATA_READY))
        self.assertFalse(is_spectrum_ready(SPECTRUMDATA_INVALID))

    def test_spectrometer_functions_exist(self):
        """Test that all spectrometer management functions exist."""
        # Basic spectrometer operations
        self.assertTrue(hasattr(self.core, 'open_spectrometer'))
        self.assertTrue(hasattr(self.core, 'close_spectrometer'))
        self.assertTrue(hasattr(self.core, 'initialize'))

        # Multi-spectrometer operations
        self.assertTrue(hasattr(self.core, 'find_all_spectrometers'))
        self.assertTrue(hasattr(self.core, 'switch_to_spectrometer'))
        self.assertTrue(hasattr(self.core, 'find_spectrometer_by_serial'))
        self.assertTrue(hasattr(self.core, 'close_all_spectrometers'))
        self.assertTrue(hasattr(self.core, 'close_spectrometer_by_serial'))
        self.assertTrue(hasattr(self.core, 'open_all_spectrometers'))
        self.assertTrue(hasattr(self.core, 'open_spectrometer_by_serial'))
        self.assertTrue(hasattr(self.core, 'initialize_by_serial'))
        self.assertTrue(hasattr(self.core, 'initialize_all'))

        # Spectrometer information
        self.assertTrue(hasattr(self.core, 'get_product_name'))
        self.assertTrue(hasattr(self.core, 'get_product_name_by_serial'))
        self.assertTrue(hasattr(self.core, 'get_product_date'))
        self.assertTrue(hasattr(self.core, 'get_product_serial'))
        self.assertTrue(hasattr(self.core, 'get_spectrometer_attributes'))
        self.assertTrue(hasattr(self.core, 'get_spectrometer_attributes_by_serial'))

    def test_spectrum_functions_exist(self):
        """Test that all spectrum acquisition functions exist."""
        # Basic spectrum operations
        self.assertTrue(hasattr(self.core, 'get_spectrum'))
        self.assertTrue(hasattr(self.core, 'get_dark_spectrum'))
        self.assertTrue(hasattr(self.core, 'read_spectrum'))
        self.assertTrue(hasattr(self.core, 'get_spectrum_ready_flag'))
        self.assertTrue(hasattr(self.core, 'set_averaging'))

        # BySerial spectrum operations
        self.assertTrue(hasattr(self.core, 'get_spectrum_by_serial'))
        self.assertTrue(hasattr(self.core, 'read_spectrum_by_serial'))
        self.assertTrue(hasattr(self.core, 'get_spectrum_ready_flag_by_serial'))
        self.assertTrue(hasattr(self.core, 'clear_spectrum_ready_flag_by_serial'))
        self.assertTrue(hasattr(self.core, 'get_dark_spectrum_by_serial'))

        # Integration time functions
        self.assertTrue(hasattr(self.core, 'set_integration_time'))
        self.assertTrue(hasattr(self.core, 'get_actual_integration_time'))
        self.assertTrue(hasattr(self.core, 'get_integration_time_maximum'))
        self.assertTrue(hasattr(self.core, 'get_integration_time_minimum'))
        self.assertTrue(hasattr(self.core, 'set_integration_time_by_serial'))
        self.assertTrue(hasattr(self.core, 'get_actual_integration_time_by_serial'))
        self.assertTrue(hasattr(self.core, 'get_integration_time_maximum_by_serial'))
        self.assertTrue(hasattr(self.core, 'get_integration_time_minimum_by_serial'))

    def test_calibration_functions_exist(self):
        """Test that all calibration functions exist."""
        # Wavelength functions
        self.assertTrue(hasattr(self.core, 'get_wavelength'))
        self.assertTrue(hasattr(self.core, 'get_wavelength_by_serial'))

        # Pixel information
        self.assertTrue(hasattr(self.core, 'get_used_pixel_start'))
        self.assertTrue(hasattr(self.core, 'get_used_pixel_end'))
        # Note: get_pixel_count and get_pixel_count_by_serial are not exported from the DLL

        # Data processing
        self.assertTrue(hasattr(self.core, 'process_data'))

    def test_advanced_functions_exist(self):
        """Test that all advanced functions exist."""
        # Temperature control
        self.assertTrue(hasattr(self.core, 'get_ccd_temperature'))
        self.assertTrue(hasattr(self.core, 'set_ccd_temperature'))
        self.assertTrue(hasattr(self.core, 'get_ccd_temperature_by_serial'))
        self.assertTrue(hasattr(self.core, 'set_ccd_temperature_by_serial'))

        # External trigger
        self.assertTrue(hasattr(self.core, 'get_external_trigger_spectrum'))
        self.assertTrue(hasattr(self.core, 'stop_external_trigger'))
        self.assertTrue(hasattr(self.core, 'get_external_trigger_spectrum_by_serial'))
        self.assertTrue(hasattr(self.core, 'stop_external_trigger_by_serial'))

        # GPIO control
        self.assertTrue(hasattr(self.core, 'set_gpio_enable_by_serial'))

    def test_function_signatures_match_c_api(self):
        """Test that function signatures match the C API."""
        # Test that functions take the expected number of arguments
        # This is a basic check - more detailed signature checking would require
        # introspection of the C functions, which is beyond the scope of this test

        # Example: getWavelength() takes no args, returns float*
        # Python wrapper should take ccd_size parameter for safety
        import inspect
        sig = inspect.signature(self.core.get_wavelength)
        self.assertEqual(len(sig.parameters), 1)  # ccd_size parameter

        # Example: getWavelengthBySerial(const char* serial) takes serial, returns float*
        # Python wrapper should take serial and ccd_size parameters
        sig = inspect.signature(self.core.get_wavelength_by_serial)
        self.assertEqual(len(sig.parameters), 2)  # serial, ccd_size parameters

    def test_error_handling_consistency(self):
        """Test that error handling is consistent across functions."""
        # Functions that return bool should return False on error
        # Functions that return data should return None on error
        # Functions that return ErrorFlag should return the actual error code

        # This test would require actual device connection to test properly
        # For now, we just verify the function exists and has the right signature
        self.assertTrue(hasattr(self.core, 'initialize'))

    def test_constants_have_expected_values(self):
        """Test that constants have the expected values from Driver_app.h."""
        # Test that constants match the C API values
        self.assertEqual(INIT_SUCCESS, 0)

        # Verify constants are accessible (Python constants aren't immutable by default)
        # but they should maintain their documented values
        original_init_success = INIT_SUCCESS
        self.assertEqual(original_init_success, 0)

    def test_error_codes_dictionary(self):
        """Test that error codes dictionary contains all expected values."""
        expected_codes = [
            INIT_SUCCESS, THREAD_ERRORFLAG, GAIT_ERRORFLAG,
            RSCFS_ERRORFLAG, RLCFS_ERRORFLAG, RWCFS_ERRORFLAG, RDCFS_ERRORFLAG
        ]

        for code in expected_codes:
            self.assertIn(code, ERROR_CODES)
            self.assertEqual(ERROR_CODES[code], get_error_name(code))

    def test_spectrum_status_codes_dictionary(self):
        """Test that spectrum status codes dictionary contains all expected values."""
        expected_codes = [SPECTRUMDATA_READY, SPECTRUMDATA_VALID, SPECTRUMDATA_INVALID]

        for code in expected_codes:
            self.assertIn(code, SPECTRUM_STATUS_CODES)
            self.assertEqual(SPECTRUM_STATUS_CODES[code], get_spectrum_status_name(code))


class TestCoreDocumentation(unittest.TestCase):
    """Test that core module documentation is complete and accurate."""

    def test_all_functions_have_docstrings(self):
        """Test that all functions have docstrings."""
        core = Core()

        # Get all methods from the Core class that are actual C API wrappers
        # Exclude internal methods like get_lib, is_dll_loaded, etc.
        internal_methods = {'get_lib', 'is_dll_loaded', '_decode_ffi_string'}
        methods = [method for method in dir(core)
                  if callable(getattr(core, method))
                  and not method.startswith('_')
                  and method not in internal_methods]

        for method_name in methods:
            method = getattr(core, method_name)
            self.assertIsNotNone(method.__doc__,
                                f"Method {method_name} should have a docstring")

            # Check that docstring mentions the C function being wrapped
            doc = method.__doc__
            self.assertIn("Wraps C function:", doc,
                         f"Method {method_name} docstring should mention the C function being wrapped")

    def test_constants_have_documentation(self):
        """Test that constants module has proper documentation."""
        from easy_spec.core.constants import __doc__
        self.assertIsNotNone(__doc__)
        self.assertIn("Driver_app.h", __doc__)


class TestCoreAliases(unittest.TestCase):
    """Test that all C-style camelCase aliases are present and correct."""
    def setUp(self):
        self.core = Core()

    def test_spectrometer_function_aliases(self):
        from easy_spec.core.spectrometer_functions import SpectrometerFunctions
        mapping = [
            ("openSpectraMeter", "open_spectrometer"),
            ("closeSpectraMeter", "close_spectrometer"),
            ("initialize", "initialize"),
            ("findSpectraMeters", "find_all_spectrometers"),
            ("switchSpectraMeters", "switch_to_spectrometer"),
            ("findSpectraMeterBySerial", "find_spectrometer_by_serial"),
            ("closeAllSpectroMeter", "close_all_spectrometers"),
            ("closeSpectroMeterBySerial", "close_spectrometer_by_serial"),
            ("openAllSpectroMeter", "open_all_spectrometers"),
            ("openSpectroMeterBySerial", "open_spectrometer_by_serial"),
            ("initializeBySerial", "initialize_by_serial"),
            ("initializeAll", "initialize_all"),
            ("getProductDate", "get_product_date"),
            ("getProductPN", "get_product_name"),
            ("getProductSN", "get_product_serial"),
            ("getProductPNBySerial", "get_product_name_by_serial"),
            ("getAttribute", "get_spectrometer_attributes"),
            ("getAttributeBySerial", "get_spectrometer_attributes_by_serial"),
        ]
        for camel, snake in mapping:
            self.assertTrue(hasattr(SpectrometerFunctions, camel))
            self.assertIs(getattr(SpectrometerFunctions, camel), getattr(SpectrometerFunctions, snake))

    def test_spectrum_function_aliases(self):
        from easy_spec.core.spectrum_functions import SpectrumFunctions
        mapping = [
            ("getSpectrum", "get_spectrum"),
            ("getDarkSpectrum", "get_dark_spectrum"),
            ("ReadSpectrum", "read_spectrum"),
            ("getSpectrumDataReadyFlag", "get_spectrum_ready_flag"),
            ("setAverage", "set_averaging"),
            ("getSpectrumBySerial", "get_spectrum_by_serial"),
            ("readSpectrumBySerial", "read_spectrum_by_serial"),
            ("getSpectrumDataReadyFlagBySerial", "get_spectrum_ready_flag_by_serial"),
            ("clearSpectrumDataReadyFlagBySerial", "clear_spectrum_ready_flag_by_serial"),
            ("getDarkSpectrumBySerial", "get_dark_spectrum_by_serial"),
            ("setIntegrationTime", "set_integration_time"),
            ("getActualIntegrationTime", "get_actual_integration_time"),
            ("getIntegrationTimeMaximum", "get_integration_time_maximum"),
            ("getIntegrationTimeMinimum", "get_integration_time_minimum"),
            ("setIntegrationTimeBySerial", "set_integration_time_by_serial"),
            ("getActualIntegrationTimeBySerial", "get_actual_integration_time_by_serial"),
            ("getIntegrationTimeMaximumBySerial", "get_integration_time_maximum_by_serial"),
            ("getIntegrationTimeMinimumBySerial", "get_integration_time_minimum_by_serial"),
        ]
        for camel, snake in mapping:
            self.assertTrue(hasattr(SpectrumFunctions, camel))
            self.assertIs(getattr(SpectrumFunctions, camel), getattr(SpectrumFunctions, snake))

    def test_calibration_function_aliases(self):
        from easy_spec.core.calibration_functions import CalibrationFunctions
        mapping = [
            ("getWavelength", "get_wavelength"),
            ("getWavelengthBySerial", "get_wavelength_by_serial"),
            ("getUsedPixelStart", "get_used_pixel_start"),
            ("getUsedPixelEnd", "get_used_pixel_end"),
            # Note: getPixelCount and getPixelCountBySerial are not exported from the DLL
            ("dataProcess", "process_data"),
        ]
        for camel, snake in mapping:
            self.assertTrue(hasattr(CalibrationFunctions, camel))
            self.assertIs(getattr(CalibrationFunctions, camel), getattr(CalibrationFunctions, snake))

    def test_advanced_function_aliases(self):
        from easy_spec.core.advanced_functions import AdvancedFunctions
        mapping = [
            ("getCCDTecTemperature", "get_ccd_temperature"),
            ("setCCDTecTemperature", "set_ccd_temperature"),
            ("getCCDTecTEMPBySerial", "get_ccd_temperature_by_serial"),
            ("setCCDTecTEMPBySerial", "set_ccd_temperature_by_serial"),
            ("getExtTrigSpectrum", "get_external_trigger_spectrum"),
            ("stopexttrig", "stop_external_trigger"),
            ("getExtTrigSpectrumBySerial", "get_external_trigger_spectrum_by_serial"),
            ("stopExtTrigBySerial", "stop_external_trigger_by_serial"),
            ("setGPIOEnableBySerial", "set_gpio_enable_by_serial"),
        ]
        for camel, snake in mapping:
            self.assertTrue(hasattr(AdvancedFunctions, camel))
            self.assertIs(getattr(AdvancedFunctions, camel), getattr(AdvancedFunctions, snake))


if __name__ == '__main__':
    unittest.main()
