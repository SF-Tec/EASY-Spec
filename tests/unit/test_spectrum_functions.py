"""
Test suite for spectrum_functions module.
Tests spectrum acquisition, integration time, and data reading functions.
"""

import inspect
import os
import sys
import unittest

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from easy_spec.core.spectrum_functions import SpectrumFunctions


class TestSpectrumFunctions(unittest.TestCase):
    """Test spectrum functions - acquisition, integration time, data reading."""

    def setUp(self):
        """Set up test fixtures."""
        self.spectrum = SpectrumFunctions()

    def test_function_existence(self):
        """Test that all expected functions exist."""
        expected_functions = [
            'get_spectrum',
            'get_dark_spectrum',
            'read_spectrum',
            'get_spectrum_ready_flag',
            'set_averaging',
            'set_integration_time',
            'get_actual_integration_time',
            'get_integration_time_maximum',
            'get_integration_time_minimum',
            'get_spectrum_by_serial',
            'read_spectrum_by_serial',
            'get_spectrum_ready_flag_by_serial',
            'clear_spectrum_ready_flag_by_serial',
            'get_dark_spectrum_by_serial',
            'set_integration_time_by_serial',
            'get_actual_integration_time_by_serial',
            'get_integration_time_maximum_by_serial',
            'get_integration_time_minimum_by_serial'
        ]

        for func_name in expected_functions:
            self.assertTrue(hasattr(self.spectrum, func_name),
                          f"Function {func_name} should exist")

    def test_function_signatures(self):
        """Test that functions have the expected signatures."""
        # Test basic spectrum operations
        sig = inspect.signature(self.spectrum.get_spectrum)
        self.assertEqual(len(sig.parameters), 1)  # integration_time parameter

        sig = inspect.signature(self.spectrum.get_dark_spectrum)
        self.assertEqual(len(sig.parameters), 1)  # integration_time parameter

        sig = inspect.signature(self.spectrum.read_spectrum)
        self.assertEqual(len(sig.parameters), 1)  # array_size parameter

        sig = inspect.signature(self.spectrum.get_spectrum_ready_flag)
        self.assertEqual(len(sig.parameters), 0)  # No parameters

        sig = inspect.signature(self.spectrum.set_averaging)
        self.assertEqual(len(sig.parameters), 1)  # averaging parameter

        # Test integration time functions
        sig = inspect.signature(self.spectrum.set_integration_time)
        self.assertEqual(len(sig.parameters), 1)  # integration_time parameter

        sig = inspect.signature(self.spectrum.get_actual_integration_time)
        self.assertEqual(len(sig.parameters), 0)  # No parameters

        sig = inspect.signature(self.spectrum.get_integration_time_maximum)
        self.assertEqual(len(sig.parameters), 0)  # No parameters

        sig = inspect.signature(self.spectrum.get_integration_time_minimum)
        self.assertEqual(len(sig.parameters), 0)  # No parameters

        # Test by-serial spectrum operations
        sig = inspect.signature(self.spectrum.get_spectrum_by_serial)
        self.assertEqual(len(sig.parameters), 2)  # serial, integration_time parameters

        sig = inspect.signature(self.spectrum.read_spectrum_by_serial)
        self.assertEqual(len(sig.parameters), 2)  # serial, array_size parameters

        sig = inspect.signature(self.spectrum.get_spectrum_ready_flag_by_serial)
        self.assertEqual(len(sig.parameters), 1)  # serial parameter

        sig = inspect.signature(self.spectrum.clear_spectrum_ready_flag_by_serial)
        self.assertEqual(len(sig.parameters), 1)  # serial parameter

        sig = inspect.signature(self.spectrum.get_dark_spectrum_by_serial)
        self.assertEqual(len(sig.parameters), 2)  # serial, integration_time parameters

        # Test by-serial integration time functions
        sig = inspect.signature(self.spectrum.set_integration_time_by_serial)
        self.assertEqual(len(sig.parameters), 2)  # serial, integration_time parameters

        sig = inspect.signature(self.spectrum.get_actual_integration_time_by_serial)
        self.assertEqual(len(sig.parameters), 1)  # serial parameter

        sig = inspect.signature(self.spectrum.get_integration_time_maximum_by_serial)
        self.assertEqual(len(sig.parameters), 1)  # serial parameter

        sig = inspect.signature(self.spectrum.get_integration_time_minimum_by_serial)
        self.assertEqual(len(sig.parameters), 1)  # serial parameter

    def test_camel_case_aliases(self):
        """Test that all C-style camelCase aliases are present and correct."""
        # Test that aliases exist and point to the correct functions
        self.assertIs(SpectrumFunctions.getSpectrum, SpectrumFunctions.get_spectrum)
        self.assertIs(SpectrumFunctions.getDarkSpectrum, SpectrumFunctions.get_dark_spectrum)
        self.assertIs(SpectrumFunctions.ReadSpectrum, SpectrumFunctions.read_spectrum)
        self.assertIs(SpectrumFunctions.getSpectrumDataReadyFlag, SpectrumFunctions.get_spectrum_ready_flag)
        self.assertIs(SpectrumFunctions.setAverage, SpectrumFunctions.set_averaging)
        self.assertIs(SpectrumFunctions.getSpectrumBySerial, SpectrumFunctions.get_spectrum_by_serial)
        self.assertIs(SpectrumFunctions.readSpectrumBySerial, SpectrumFunctions.read_spectrum_by_serial)
        self.assertIs(SpectrumFunctions.getSpectrumDataReadyFlagBySerial, SpectrumFunctions.get_spectrum_ready_flag_by_serial)
        self.assertIs(SpectrumFunctions.clearSpectrumDataReadyFlagBySerial, SpectrumFunctions.clear_spectrum_ready_flag_by_serial)
        self.assertIs(SpectrumFunctions.getDarkSpectrumBySerial, SpectrumFunctions.get_dark_spectrum_by_serial)
        self.assertIs(SpectrumFunctions.setIntegrationTime, SpectrumFunctions.set_integration_time)
        self.assertIs(SpectrumFunctions.getActualIntegrationTime, SpectrumFunctions.get_actual_integration_time)
        self.assertIs(SpectrumFunctions.getIntegrationTimeMaximum, SpectrumFunctions.get_integration_time_maximum)
        self.assertIs(SpectrumFunctions.getIntegrationTimeMinimum, SpectrumFunctions.get_integration_time_minimum)
        self.assertIs(SpectrumFunctions.setIntegrationTimeBySerial, SpectrumFunctions.set_integration_time_by_serial)
        self.assertIs(SpectrumFunctions.getActualIntegrationTimeBySerial, SpectrumFunctions.get_actual_integration_time_by_serial)
        self.assertIs(SpectrumFunctions.getIntegrationTimeMaximumBySerial, SpectrumFunctions.get_integration_time_maximum_by_serial)
        self.assertIs(SpectrumFunctions.getIntegrationTimeMinimumBySerial, SpectrumFunctions.get_integration_time_minimum_by_serial)

    def test_docstrings_exist(self):
        """Test that all functions have proper docstrings."""
        functions = [
            'get_spectrum',
            'get_dark_spectrum',
            'read_spectrum',
            'get_spectrum_ready_flag',
            'set_averaging',
            'set_integration_time',
            'get_actual_integration_time',
            'get_integration_time_maximum',
            'get_integration_time_minimum',
            'get_spectrum_by_serial',
            'read_spectrum_by_serial',
            'get_spectrum_ready_flag_by_serial',
            'clear_spectrum_ready_flag_by_serial',
            'get_dark_spectrum_by_serial',
            'set_integration_time_by_serial',
            'get_actual_integration_time_by_serial',
            'get_integration_time_maximum_by_serial',
            'get_integration_time_minimum_by_serial'
        ]

        for func_name in functions:
            func = getattr(self.spectrum, func_name)
            self.assertIsNotNone(func.__doc__, f"Function {func_name} should have a docstring")
            self.assertIn("Wraps C function:", func.__doc__,
                         f"Function {func_name} docstring should mention the C function being wrapped")

    def test_return_types(self):
        """Test that functions have the expected return types."""
        # Boolean functions
        self.assertEqual(self.spectrum.get_spectrum.__annotations__.get('return'), bool)
        self.assertEqual(self.spectrum.get_dark_spectrum.__annotations__.get('return'), bool)
        self.assertEqual(self.spectrum.set_averaging.__annotations__.get('return'), bool)
        self.assertEqual(self.spectrum.set_integration_time.__annotations__.get('return'), bool)
        self.assertEqual(self.spectrum.get_spectrum_by_serial.__annotations__.get('return'), bool)
        self.assertEqual(self.spectrum.get_dark_spectrum_by_serial.__annotations__.get('return'), bool)
        self.assertEqual(self.spectrum.set_integration_time_by_serial.__annotations__.get('return'), bool)

        # Integer functions
        self.assertEqual(self.spectrum.get_spectrum_ready_flag.__annotations__.get('return'), int)
        self.assertEqual(self.spectrum.get_actual_integration_time.__annotations__.get('return'), int)
        self.assertEqual(self.spectrum.get_integration_time_maximum.__annotations__.get('return'), int)
        self.assertEqual(self.spectrum.get_integration_time_minimum.__annotations__.get('return'), int)
        self.assertEqual(self.spectrum.get_spectrum_ready_flag_by_serial.__annotations__.get('return'), int)
        self.assertEqual(self.spectrum.get_actual_integration_time_by_serial.__annotations__.get('return'), int)
        self.assertEqual(self.spectrum.get_integration_time_maximum_by_serial.__annotations__.get('return'), int)
        self.assertEqual(self.spectrum.get_integration_time_minimum_by_serial.__annotations__.get('return'), int)

        # List functions
        self.assertEqual(self.spectrum.read_spectrum.__annotations__.get('return'), list[float] | None)
        self.assertEqual(self.spectrum.read_spectrum_by_serial.__annotations__.get('return'), list[float] | None)

        # Boolean functions (void functions that return bool)
        self.assertEqual(self.spectrum.clear_spectrum_ready_flag_by_serial.__annotations__.get('return'), bool)


if __name__ == '__main__':
    unittest.main()
