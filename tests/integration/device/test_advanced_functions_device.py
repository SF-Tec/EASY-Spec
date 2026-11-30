"""
Device-interaction test suite for advanced_functions module.
Tests temperature, external trigger, and GPIO functions with actual hardware.
"""

import os
import sys
import time
import unittest
from typing import ClassVar

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from easy_spec.core import Core


class TestAdvancedFunctionsDevice(unittest.TestCase):
    """Test advanced functions with actual device - temperature, external trigger, GPIO control."""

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

    def test_ccd_temperature_functions(self) -> None:
        """Test CCD temperature control functions."""
        print("\n🌡️ Testing CCD temperature functions...")

        # Test getting current temperature
        temperature = self.core.get_ccd_temperature_by_serial(self.device_serial)
        print(f"   Current temperature: {temperature}")
        self.assertIsNotNone(temperature)
        self.assertIsInstance(temperature, str)

        # Test setting temperature (try a safe value)
        # Note: We'll use a moderate temperature to avoid stressing the device
        test_temp = 25  # 25°C should be safe
        success = self.core.set_ccd_temperature_by_serial(self.device_serial, test_temp)
        print(f"   Set temperature to {test_temp}°C: {success}")
        self.assertTrue(success)

        # Wait a moment for temperature to stabilize
        time.sleep(2)

        # Check if temperature was set
        new_temp = self.core.get_ccd_temperature_by_serial(self.device_serial)
        print(f"   New temperature: {new_temp}")
        self.assertIsNotNone(new_temp)

    def test_external_trigger_functions(self) -> None:
        """Test external trigger functions."""
        print("\n⚡ Testing external trigger functions...")

        # Test getting external trigger spectrum
        integration_time = 1000  # 1ms
        success = self.core.get_external_trigger_spectrum_by_serial(
            self.device_serial, integration_time
        )
        print(f"   Get external trigger spectrum: {success}")
        self.assertTrue(success)

        # Test stopping external trigger
        success = self.core.stop_external_trigger_by_serial(self.device_serial)
        print(f"   Stop external trigger: {success}")
        self.assertTrue(success)

    def test_gpio_enable_functions(self) -> None:
        """Test GPIO enable functions."""
        print("\n🔌 Testing GPIO enable functions...")

        # Test setting GPIO enable (try a safe value)
        enable_data = 0x01  # Enable GPIO 0
        success = self.core.set_gpio_enable_by_serial(self.device_serial, enable_data)
        print(f"   Set GPIO enable to 0x{enable_data:02X}: {success}")
        self.assertTrue(success)

    def test_temperature_range(self) -> None:
        """Test temperature setting across a safe range."""
        print("\n🌡️ Testing temperature range...")

        # Test a few safe temperatures
        test_temps = [20, 25, 30]  # Safe range

        for temp in test_temps:
            success = self.core.set_ccd_temperature_by_serial(self.device_serial, temp)
            print(f"   Set temperature to {temp}°C: {success}")
            self.assertTrue(success)

            # Wait briefly
            time.sleep(1)

            # Check temperature
            current_temp = self.core.get_ccd_temperature_by_serial(self.device_serial)
            print(f"   Current temperature: {current_temp}")

    def test_trigger_integration_times(self) -> None:
        """Test external trigger with different integration times."""
        print("\n⚡ Testing trigger with different integration times...")

        integration_times = [1000, 5000, 10000]  # 1ms, 5ms, 10ms

        for it in integration_times:
            success = self.core.get_external_trigger_spectrum_by_serial(
                self.device_serial, it
            )
            print(f"   Trigger with {it}µs integration: {success}")
            self.assertTrue(success)

            # Stop trigger
            self.core.stop_external_trigger_by_serial(self.device_serial)
            time.sleep(0.1)  # Brief pause

    def test_gpio_values(self) -> None:
        """Test GPIO enable with different values."""
        print("\n🔌 Testing GPIO with different values...")

        gpio_values = [0x00, 0x01, 0x0F, 0xFF]  # Various enable patterns

        for gpio in gpio_values:
            success = self.core.set_gpio_enable_by_serial(self.device_serial, gpio)
            print(f"   Set GPIO to 0x{gpio:02X}: {success}")
            self.assertTrue(success)


if __name__ == '__main__':
    unittest.main()
