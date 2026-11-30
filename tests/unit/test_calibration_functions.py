"""
Test suite for calibration_functions module.
Tests wavelength calibration, pixel information, and data processing functions.
"""

import inspect
import os
import sys
import unittest

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from easy_spec.core.calibration_functions import CalibrationFunctions


class TestCalibrationFunctions(unittest.TestCase):
    """Test calibration functions - wavelength, pixel info, data processing."""

    def setUp(self):
        """Set up test fixtures."""
        self.calibration = CalibrationFunctions()

    def test_function_existence(self):
        """Test that all expected functions exist."""
        expected_functions = [
            'get_wavelength',
            'get_wavelength_by_serial',
            'get_used_pixel_start',
            'get_used_pixel_end',
            'process_data'
        ]

        for func_name in expected_functions:
            self.assertTrue(hasattr(self.calibration, func_name),
                          f"Function {func_name} should exist")

    def test_function_signatures(self):
        """Test that functions have the expected signatures."""
        # Test get_wavelength signature
        sig = inspect.signature(self.calibration.get_wavelength)
        self.assertEqual(len(sig.parameters), 1)  # ccd_size parameter

        # Test get_wavelength_by_serial signature
        sig = inspect.signature(self.calibration.get_wavelength_by_serial)
        self.assertEqual(len(sig.parameters), 2)  # serial, ccd_size parameters

        # Test get_used_pixel_start signature
        sig = inspect.signature(self.calibration.get_used_pixel_start)
        self.assertEqual(len(sig.parameters), 0)  # No parameters

        # Test get_used_pixel_end signature
        sig = inspect.signature(self.calibration.get_used_pixel_end)
        self.assertEqual(len(sig.parameters), 0)  # No parameters

        # Test process_data signature
        sig = inspect.signature(self.calibration.process_data)
        self.assertEqual(len(sig.parameters), 5)  # data, smooth_level, deduct_dark, nonlinear_correct, shape_calibration parameters

    def test_camel_case_aliases(self):
        """Test that all C-style camelCase aliases are present and correct."""
        # Test that aliases exist and point to the correct functions
        self.assertIs(CalibrationFunctions.getWavelength, CalibrationFunctions.get_wavelength)
        self.assertIs(CalibrationFunctions.getWavelengthBySerial, CalibrationFunctions.get_wavelength_by_serial)
        self.assertIs(CalibrationFunctions.getUsedPixelStart, CalibrationFunctions.get_used_pixel_start)
        self.assertIs(CalibrationFunctions.getUsedPixelEnd, CalibrationFunctions.get_used_pixel_end)
        self.assertIs(CalibrationFunctions.dataProcess, CalibrationFunctions.process_data)

    def test_docstrings_exist(self):
        """Test that all functions have proper docstrings."""
        functions = [
            'get_wavelength',
            'get_wavelength_by_serial',
            'get_used_pixel_start',
            'get_used_pixel_end',
            'process_data'
        ]

        for func_name in functions:
            func = getattr(self.calibration, func_name)
            self.assertIsNotNone(func.__doc__, f"Function {func_name} should have a docstring")
            self.assertIn("Wraps C function:", func.__doc__,
                         f"Function {func_name} docstring should mention the C function being wrapped")

    def test_return_types(self):
        """Test that functions have the expected return types."""
        # Wavelength functions should return list[float] | None
        self.assertEqual(self.calibration.get_wavelength.__annotations__.get('return'), list[float] | None)
        self.assertEqual(self.calibration.get_wavelength_by_serial.__annotations__.get('return'), list[float] | None)

        # Pixel functions should return int
        self.assertEqual(self.calibration.get_used_pixel_start.__annotations__.get('return'), int)
        self.assertEqual(self.calibration.get_used_pixel_end.__annotations__.get('return'), int)

        # Process data function should return list[float] | None
        self.assertEqual(self.calibration.process_data.__annotations__.get('return'), list[float] | None)


if __name__ == '__main__':
    unittest.main()
