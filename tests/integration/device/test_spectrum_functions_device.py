"""
Device-interaction test suite for spectrum_functions module.
Tests spectrum acquisition, timing, averaging, and status with actual hardware.
"""

import os
import sys
import time
import unittest
from typing import ClassVar

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from easy_spec.core import Core


class TestSpectrumFunctionsDevice(unittest.TestCase):
    """Test spectrum functions with actual device - acquisition, timing, averaging, status."""

    # Type annotations for class attributes to fix type checker issues
    core: ClassVar[Core]
    device_serial: ClassVar[str]

    @classmethod
    def setUpClass(cls) -> None:
        """Set up test fixtures with device connection."""
        cls.core = Core()

        # Discover and connect to device
        devices = cls.core.find_all_spectrometers()
        if not devices:
            raise unittest.SkipTest("No devices found - skipping device tests")

        cls.device_serial = devices[0]
        print(f"🔗 Testing with device: {cls.device_serial}")

        # Open and initialize device
        success = cls.core.open_spectrometer_by_serial(cls.device_serial)
        if not success:
            raise unittest.SkipTest(f"Could not open device {cls.device_serial}")

        init_result = cls.core.initialize_by_serial(cls.device_serial)
        if init_result != 0:
            raise unittest.SkipTest(f"Could not initialize device {cls.device_serial}")

    @classmethod
    def tearDownClass(cls) -> None:
        """Clean up device connection."""
        if hasattr(cls, 'core') and hasattr(cls, 'device_serial'):
            cls.core.close_spectrometer_by_serial(cls.device_serial)

    def test_spectrum_acquisition(self) -> None:
        """Test spectrum acquisition functions."""
        print("\n📊 Testing spectrum acquisition...")

        # Test different integration times
        integration_times = [1000, 5000, 10000]  # 1ms, 5ms, 10ms

        for it in integration_times:
            success = self.core.get_spectrum_by_serial(self.device_serial, it)
            print(f"   Get spectrum with {it}µs integration: {success}")
            self.assertTrue(success)

            # Wait for acquisition
            time.sleep(0.1)

            # Check if spectrum is ready
            ready_flag = self.core.get_spectrum_ready_flag_by_serial(self.device_serial)
            print(f"   Spectrum ready flag: {ready_flag}")
            self.assertIsInstance(ready_flag, int)

    def test_spectrum_reading(self) -> None:
        """Test spectrum reading functions."""
        print("\n📖 Testing spectrum reading...")

        # Set integration time
        integration_time = 5000  # 5ms
        success = self.core.set_integration_time_by_serial(self.device_serial, integration_time)
        print(f"   Set integration time to {integration_time}µs: {success}")
        self.assertTrue(success)

        # Get spectrum
        success = self.core.get_spectrum_by_serial(self.device_serial, integration_time)
        print(f"   Get spectrum: {success}")
        self.assertTrue(success)

        # Wait for acquisition
        time.sleep(0.2)

        # Read spectrum data
        array_size = 2048  # Standard array size
        spectrum_data = self.core.read_spectrum_by_serial(self.device_serial, array_size)
        print(f"   Read spectrum data: {len(spectrum_data) if spectrum_data else 0} points")
        self.assertIsNotNone(spectrum_data)
        self.assertIsInstance(spectrum_data, list)

        if spectrum_data:
            self.assertIsInstance(spectrum_data[0], float)
            self.assertGreater(len(spectrum_data), 0)

    def test_dark_spectrum(self) -> None:
        """Test dark spectrum acquisition."""
        print("\n🌑 Testing dark spectrum...")

        # Test getting dark spectrum
        integration_time = 10000  # 10ms
        success = self.core.get_dark_spectrum_by_serial(self.device_serial, integration_time)
        print(f"   Get dark spectrum with {integration_time}µs integration: {success}")
        self.assertTrue(success)

        # Wait for acquisition
        time.sleep(0.2)

        # Read dark spectrum data
        array_size = 2048
        dark_data = self.core.read_spectrum_by_serial(self.device_serial, array_size)
        print(f"   Dark spectrum data: {len(dark_data) if dark_data else 0} points")
        self.assertIsNotNone(dark_data)

        if dark_data:
            self.assertIsInstance(dark_data[0], float)

    def test_integration_time_control(self) -> None:
        """Test integration time control functions."""
        print("\n⏱️ Testing integration time control...")

        # Test getting integration time limits
        min_time = self.core.get_integration_time_minimum_by_serial(self.device_serial)
        max_time = self.core.get_integration_time_maximum_by_serial(self.device_serial)
        print(f"   Integration time range: {min_time} - {max_time} µs")
        self.assertIsInstance(min_time, int)
        self.assertIsInstance(max_time, int)

        # Test setting different integration times
        test_times = [min_time, (min_time + max_time) // 2, max_time]

        for test_time in test_times:
            success = self.core.set_integration_time_by_serial(self.device_serial, test_time)
            print(f"   Set integration time to {test_time}µs: {success}")
            self.assertTrue(success)

            # Get actual integration time
            actual_time = self.core.get_actual_integration_time_by_serial(self.device_serial)
            print(f"   Actual integration time: {actual_time}µs")
            self.assertIsInstance(actual_time, int)
            self.assertGreaterEqual(actual_time, min_time)

    def test_averaging(self) -> None:
        """Test averaging functions."""
        print("\n📈 Testing averaging...")

        # Test setting averaging
        averaging = 4  # 4 averages
        success = self.core.set_averaging(averaging)
        print(f"   Set averaging to {averaging}: {success}")
        self.assertTrue(success)

        # Test spectrum acquisition with averaging
        integration_time = 5000
        success = self.core.get_spectrum_by_serial(self.device_serial, integration_time)
        print(f"   Get spectrum with averaging: {success}")
        self.assertTrue(success)

        # Wait for acquisition
        time.sleep(0.3)

        # Read averaged spectrum
        array_size = 2048
        spectrum_data = self.core.read_spectrum_by_serial(self.device_serial, array_size)
        print(f"   Averaged spectrum data: {len(spectrum_data) if spectrum_data else 0} points")
        self.assertIsNotNone(spectrum_data)

        if spectrum_data:
            self.assertIsInstance(spectrum_data[0], float)

    def test_spectrum_ready_flags(self) -> None:
        """Test spectrum ready flag functions."""
        print("\n🚩 Testing spectrum ready flags...")

        # Clear ready flag
        success = self.core.clear_spectrum_ready_flag_by_serial(self.device_serial)
        print(f"   Clear ready flag: {success}")
        self.assertTrue(success)

        # Check ready flag
        ready_flag = self.core.get_spectrum_ready_flag_by_serial(self.device_serial)
        print(f"   Ready flag after clear: {ready_flag}")
        self.assertIsInstance(ready_flag, int)

        # Get spectrum to set flag
        integration_time = 3000
        success = self.core.get_spectrum_by_serial(self.device_serial, integration_time)
        print(f"   Get spectrum to set flag: {success}")
        self.assertTrue(success)

        # Wait and check flag again
        time.sleep(0.2)
        ready_flag = self.core.get_spectrum_ready_flag_by_serial(self.device_serial)
        print(f"   Ready flag after acquisition: {ready_flag}")
        self.assertIsInstance(ready_flag, int)

    def test_spectrum_data_validation(self) -> None:
        """Test spectrum data validation with different array sizes."""
        print("\n✅ Testing spectrum data validation...")

        # Set reasonable integration time
        integration_time = 5000
        success = self.core.set_integration_time_by_serial(self.device_serial, integration_time)
        self.assertTrue(success)

        # Get spectrum
        success = self.core.get_spectrum_by_serial(self.device_serial, integration_time)
        self.assertTrue(success)

        # Wait for acquisition
        time.sleep(0.2)

        # Test reading with different array sizes
        array_sizes = [1024, 2048, 4096]

        for array_size in array_sizes:
            spectrum_data = self.core.read_spectrum_by_serial(self.device_serial, array_size)
            print(f"   Array size {array_size}: {len(spectrum_data) if spectrum_data else 0} points")

            if spectrum_data:
                self.assertIsInstance(spectrum_data[0], float)
                self.assertEqual(len(spectrum_data), array_size)

                # Check data range
                min_val = min(spectrum_data)
                max_val = max(spectrum_data)
                print(f"   Data range: {min_val:.2f} - {max_val:.2f}")

    def test_integration_time_limits(self) -> None:
        """Test integration time limit functions."""
        print("\n🔒 Testing integration time limits...")

        # Get limits
        min_time = self.core.get_integration_time_minimum_by_serial(self.device_serial)
        max_time = self.core.get_integration_time_maximum_by_serial(self.device_serial)

        print(f"   Time limits: {min_time} - {max_time} µs")

        # Test setting minimum time
        success = self.core.set_integration_time_by_serial(self.device_serial, min_time)
        print(f"   Set to minimum ({min_time}µs): {success}")
        self.assertTrue(success)

        # Test setting maximum time
        success = self.core.set_integration_time_by_serial(self.device_serial, max_time)
        print(f"   Set to maximum ({max_time}µs): {success}")
        self.assertTrue(success)

        # Test setting middle value
        mid_time = (min_time + max_time) // 2
        success = self.core.set_integration_time_by_serial(self.device_serial, mid_time)
        print(f"   Set to middle ({mid_time}µs): {success}")
        self.assertTrue(success)


if __name__ == '__main__':
    unittest.main()
