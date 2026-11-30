"""
Test suite for spectrometer_functions module.
Tests spectrometer management, device discovery, and product information functions.
"""

import inspect
import os
import sys
import unittest

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from easy_spec.core.spectrometer_functions import SpectrometerFunctions


class TestSpectrometerFunctions(unittest.TestCase):
    """Test spectrometer functions - management, discovery, product info."""

    def setUp(self):
        """Set up test fixtures."""
        self.spectrometer = SpectrometerFunctions()

    def test_function_existence(self):
        """Test that all expected functions exist."""
        expected_functions = [
            'open_spectrometer',
            'close_spectrometer',
            'initialize',
            'find_all_spectrometers',
            'switch_to_spectrometer',
            'find_spectrometer_by_serial',
            'open_spectrometer_by_serial',
            'close_spectrometer_by_serial',
            'initialize_by_serial',
            'initialize_all',
            'open_all_spectrometers',
            'close_all_spectrometers',
            'get_product_name',
            'get_product_name_by_serial',
            'get_product_date',
            'get_product_serial',
            'get_spectrometer_attributes',
            'get_spectrometer_attributes_by_serial'
        ]

        for func_name in expected_functions:
            self.assertTrue(hasattr(self.spectrometer, func_name),
                          f"Function {func_name} should exist")

    def test_function_signatures(self):
        """Test that functions have the expected signatures."""
        # Test basic spectrometer operations
        sig = inspect.signature(self.spectrometer.open_spectrometer)
        self.assertEqual(len(sig.parameters), 0)  # No parameters

        sig = inspect.signature(self.spectrometer.close_spectrometer)
        self.assertEqual(len(sig.parameters), 0)  # No parameters

        sig = inspect.signature(self.spectrometer.initialize)
        self.assertEqual(len(sig.parameters), 0)  # No parameters

        sig = inspect.signature(self.spectrometer.find_all_spectrometers)
        self.assertEqual(len(sig.parameters), 0)  # No parameters

        # Test by-serial operations
        sig = inspect.signature(self.spectrometer.switch_to_spectrometer)
        self.assertEqual(len(sig.parameters), 1)  # serial parameter

        sig = inspect.signature(self.spectrometer.find_spectrometer_by_serial)
        self.assertEqual(len(sig.parameters), 1)  # serial parameter

        sig = inspect.signature(self.spectrometer.open_spectrometer_by_serial)
        self.assertEqual(len(sig.parameters), 1)  # serial parameter

        sig = inspect.signature(self.spectrometer.close_spectrometer_by_serial)
        self.assertEqual(len(sig.parameters), 1)  # serial parameter

        sig = inspect.signature(self.spectrometer.initialize_by_serial)
        self.assertEqual(len(sig.parameters), 1)  # serial parameter

        # Test product information functions
        sig = inspect.signature(self.spectrometer.get_product_name)
        self.assertEqual(len(sig.parameters), 0)  # No parameters

        sig = inspect.signature(self.spectrometer.get_product_name_by_serial)
        self.assertEqual(len(sig.parameters), 1)  # serial parameter

        sig = inspect.signature(self.spectrometer.get_product_date)
        self.assertEqual(len(sig.parameters), 0)  # No parameters

        sig = inspect.signature(self.spectrometer.get_product_serial)
        self.assertEqual(len(sig.parameters), 0)  # No parameters

        sig = inspect.signature(self.spectrometer.get_spectrometer_attributes)
        self.assertEqual(len(sig.parameters), 0)  # No parameters

        sig = inspect.signature(self.spectrometer.get_spectrometer_attributes_by_serial)
        self.assertEqual(len(sig.parameters), 1)  # serial parameter

    def test_camel_case_aliases(self):
        """Test that all C-style camelCase aliases are present and correct."""
        # Test that aliases exist and point to the correct functions
        self.assertIs(SpectrometerFunctions.openSpectraMeter, SpectrometerFunctions.open_spectrometer)
        self.assertIs(SpectrometerFunctions.closeSpectraMeter, SpectrometerFunctions.close_spectrometer)
        self.assertIs(SpectrometerFunctions.initialize, SpectrometerFunctions.initialize)
        self.assertIs(SpectrometerFunctions.findSpectraMeters, SpectrometerFunctions.find_all_spectrometers)
        self.assertIs(SpectrometerFunctions.switchSpectraMeters, SpectrometerFunctions.switch_to_spectrometer)
        self.assertIs(SpectrometerFunctions.findSpectraMeterBySerial, SpectrometerFunctions.find_spectrometer_by_serial)
        self.assertIs(SpectrometerFunctions.closeAllSpectroMeter, SpectrometerFunctions.close_all_spectrometers)
        self.assertIs(SpectrometerFunctions.closeSpectroMeterBySerial, SpectrometerFunctions.close_spectrometer_by_serial)
        self.assertIs(SpectrometerFunctions.openAllSpectroMeter, SpectrometerFunctions.open_all_spectrometers)
        self.assertIs(SpectrometerFunctions.openSpectroMeterBySerial, SpectrometerFunctions.open_spectrometer_by_serial)
        self.assertIs(SpectrometerFunctions.initializeBySerial, SpectrometerFunctions.initialize_by_serial)
        self.assertIs(SpectrometerFunctions.initializeAll, SpectrometerFunctions.initialize_all)
        self.assertIs(SpectrometerFunctions.getProductDate, SpectrometerFunctions.get_product_date)
        self.assertIs(SpectrometerFunctions.getProductPN, SpectrometerFunctions.get_product_name)
        self.assertIs(SpectrometerFunctions.getProductSN, SpectrometerFunctions.get_product_serial)
        self.assertIs(SpectrometerFunctions.getProductPNBySerial, SpectrometerFunctions.get_product_name_by_serial)
        self.assertIs(SpectrometerFunctions.getAttribute, SpectrometerFunctions.get_spectrometer_attributes)
        self.assertIs(SpectrometerFunctions.getAttributeBySerial, SpectrometerFunctions.get_spectrometer_attributes_by_serial)

    def test_docstrings_exist(self):
        """Test that all functions have proper docstrings."""
        functions = [
            'open_spectrometer',
            'close_spectrometer',
            'initialize',
            'find_all_spectrometers',
            'switch_to_spectrometer',
            'find_spectrometer_by_serial',
            'open_spectrometer_by_serial',
            'close_spectrometer_by_serial',
            'initialize_by_serial',
            'initialize_all',
            'open_all_spectrometers',
            'close_all_spectrometers',
            'get_product_name',
            'get_product_name_by_serial',
            'get_product_date',
            'get_product_serial',
            'get_spectrometer_attributes',
            'get_spectrometer_attributes_by_serial'
        ]

        for func_name in functions:
            func = getattr(self.spectrometer, func_name)
            self.assertIsNotNone(func.__doc__, f"Function {func_name} should have a docstring")
            self.assertIn("Wraps C function:", func.__doc__,
                         f"Function {func_name} docstring should mention the C function being wrapped")

    def test_return_types(self):
        """Test that functions have the expected return types."""
        # Boolean functions
        self.assertEqual(self.spectrometer.open_spectrometer.__annotations__.get('return'), bool)
        self.assertEqual(self.spectrometer.close_spectrometer.__annotations__.get('return'), bool)
        self.assertEqual(self.spectrometer.switch_to_spectrometer.__annotations__.get('return'), bool)
        self.assertEqual(self.spectrometer.find_spectrometer_by_serial.__annotations__.get('return'), bool)
        self.assertEqual(self.spectrometer.open_spectrometer_by_serial.__annotations__.get('return'), bool)
        self.assertEqual(self.spectrometer.close_spectrometer_by_serial.__annotations__.get('return'), bool)
        self.assertEqual(self.spectrometer.open_all_spectrometers.__annotations__.get('return'), bool)
        self.assertEqual(self.spectrometer.close_all_spectrometers.__annotations__.get('return'), bool)

        # Integer functions (error codes)
        self.assertEqual(self.spectrometer.initialize.__annotations__.get('return'), int)
        self.assertEqual(self.spectrometer.initialize_by_serial.__annotations__.get('return'), int)
        self.assertEqual(self.spectrometer.initialize_all.__annotations__.get('return'), int)
        self.assertEqual(self.spectrometer.get_spectrometer_attributes.__annotations__.get('return'), int)
        self.assertEqual(self.spectrometer.get_spectrometer_attributes_by_serial.__annotations__.get('return'), int)

        # String functions
        self.assertEqual(self.spectrometer.get_product_name.__annotations__.get('return'), str | None)
        self.assertEqual(self.spectrometer.get_product_name_by_serial.__annotations__.get('return'), str | None)
        self.assertEqual(self.spectrometer.get_product_date.__annotations__.get('return'), str | None)
        self.assertEqual(self.spectrometer.get_product_serial.__annotations__.get('return'), str | None)

        # List functions
        self.assertEqual(self.spectrometer.find_all_spectrometers.__annotations__.get('return'), list[str])


if __name__ == '__main__':
    unittest.main()
