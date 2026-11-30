"""
Test suite for advanced_functions module.
Tests temperature, external trigger, and GPIO functions.
"""

import inspect
import os
import sys
import unittest

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from easy_spec.core.advanced_functions import AdvancedFunctions


class TestAdvancedFunctions(unittest.TestCase):
    """Test advanced functions - temperature, external trigger, GPIO control."""

    def setUp(self):
        """Set up test fixtures."""
        self.advanced = AdvancedFunctions()

    def test_function_existence(self):
        """Test that all expected functions exist."""
        expected_functions = [
            'get_ccd_temperature',
            'set_ccd_temperature',
            'get_ccd_temperature_by_serial',
            'set_ccd_temperature_by_serial',
            'get_external_trigger_spectrum',
            'stop_external_trigger',
            'get_external_trigger_spectrum_by_serial',
            'stop_external_trigger_by_serial',
            'set_gpio_enable_by_serial'
        ]

        for func_name in expected_functions:
            self.assertTrue(hasattr(self.advanced, func_name),
                          f"Function {func_name} should exist")

    def test_function_signatures(self):
        """Test that functions have the expected signatures."""
        # Test get_ccd_temperature signature
        sig = inspect.signature(self.advanced.get_ccd_temperature)
        self.assertEqual(len(sig.parameters), 0)  # No parameters

        # Test set_ccd_temperature signature
        sig = inspect.signature(self.advanced.set_ccd_temperature)
        self.assertEqual(len(sig.parameters), 1)  # temperature parameter

        # Test get_ccd_temperature_by_serial signature
        sig = inspect.signature(self.advanced.get_ccd_temperature_by_serial)
        self.assertEqual(len(sig.parameters), 1)  # serial parameter

        # Test set_ccd_temperature_by_serial signature
        sig = inspect.signature(self.advanced.set_ccd_temperature_by_serial)
        self.assertEqual(len(sig.parameters), 2)  # serial, temperature parameters

        # Test get_external_trigger_spectrum signature
        sig = inspect.signature(self.advanced.get_external_trigger_spectrum)
        self.assertEqual(len(sig.parameters), 1)  # integration_time parameter

        # Test stop_external_trigger signature
        sig = inspect.signature(self.advanced.stop_external_trigger)
        self.assertEqual(len(sig.parameters), 0)  # No parameters

        # Test get_external_trigger_spectrum_by_serial signature
        sig = inspect.signature(self.advanced.get_external_trigger_spectrum_by_serial)
        self.assertEqual(len(sig.parameters), 2)  # serial, integration_time parameters

        # Test stop_external_trigger_by_serial signature
        sig = inspect.signature(self.advanced.stop_external_trigger_by_serial)
        self.assertEqual(len(sig.parameters), 1)  # serial parameter

        # Test set_gpio_enable_by_serial signature
        sig = inspect.signature(self.advanced.set_gpio_enable_by_serial)
        self.assertEqual(len(sig.parameters), 2)  # serial, enable_data parameters

    def test_camel_case_aliases(self):
        """Test that all C-style camelCase aliases are present and correct."""
        # Test that aliases exist and point to the correct functions
        self.assertIs(AdvancedFunctions.getCCDTecTemperature, AdvancedFunctions.get_ccd_temperature)
        self.assertIs(AdvancedFunctions.setCCDTecTemperature, AdvancedFunctions.set_ccd_temperature)
        self.assertIs(AdvancedFunctions.getCCDTecTEMPBySerial, AdvancedFunctions.get_ccd_temperature_by_serial)
        self.assertIs(AdvancedFunctions.setCCDTecTEMPBySerial, AdvancedFunctions.set_ccd_temperature_by_serial)
        self.assertIs(AdvancedFunctions.getExtTrigSpectrum, AdvancedFunctions.get_external_trigger_spectrum)
        self.assertIs(AdvancedFunctions.stopexttrig, AdvancedFunctions.stop_external_trigger)
        self.assertIs(AdvancedFunctions.getExtTrigSpectrumBySerial, AdvancedFunctions.get_external_trigger_spectrum_by_serial)
        self.assertIs(AdvancedFunctions.stopExtTrigBySerial, AdvancedFunctions.stop_external_trigger_by_serial)
        self.assertIs(AdvancedFunctions.setGPIOEnableBySerial, AdvancedFunctions.set_gpio_enable_by_serial)

    def test_docstrings_exist(self):
        """Test that all functions have proper docstrings."""
        functions = [
            'get_ccd_temperature',
            'set_ccd_temperature',
            'get_ccd_temperature_by_serial',
            'set_ccd_temperature_by_serial',
            'get_external_trigger_spectrum',
            'stop_external_trigger',
            'get_external_trigger_spectrum_by_serial',
            'stop_external_trigger_by_serial',
            'set_gpio_enable_by_serial'
        ]

        for func_name in functions:
            func = getattr(self.advanced, func_name)
            self.assertIsNotNone(func.__doc__, f"Function {func_name} should have a docstring")
            self.assertIn("Wraps C function:", func.__doc__,
                         f"Function {func_name} docstring should mention the C function being wrapped")

    def test_return_types(self):
        """Test that functions have the expected return types."""
        # Temperature functions should return str | None or bool
        self.assertEqual(self.advanced.get_ccd_temperature.__annotations__.get('return'), str | None)
        self.assertEqual(self.advanced.set_ccd_temperature.__annotations__.get('return'), bool)
        self.assertEqual(self.advanced.get_ccd_temperature_by_serial.__annotations__.get('return'), str | None)
        self.assertEqual(self.advanced.set_ccd_temperature_by_serial.__annotations__.get('return'), bool)

        # External trigger functions should return bool or None
        self.assertEqual(self.advanced.get_external_trigger_spectrum.__annotations__.get('return'), bool)
        self.assertEqual(self.advanced.stop_external_trigger.__annotations__.get('return'), None)
        self.assertEqual(self.advanced.get_external_trigger_spectrum_by_serial.__annotations__.get('return'), bool)
        self.assertEqual(self.advanced.stop_external_trigger_by_serial.__annotations__.get('return'), None)

        # GPIO function should return bool
        self.assertEqual(self.advanced.set_gpio_enable_by_serial.__annotations__.get('return'), bool)


if __name__ == '__main__':
    unittest.main()
