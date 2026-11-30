"""
Device-interaction test suite for spectrometer_functions module.
Tests device discovery, connection, initialization, and information with actual hardware.
"""

import os
import sys
import unittest
from typing import ClassVar

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from easy_spec.core import Core


class TestSpectrometerFunctionsDevice(unittest.TestCase):
    """Test spectrometer functions with actual device - discovery, connection, information."""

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

    def test_device_discovery(self) -> None:
        """Test device discovery functions."""
        print("\n🔍 Testing device discovery...")

        # Test finding all spectrometers
        devices = self.core.find_all_spectrometers()
        print(f"   Found {len(devices)} device(s)")
        self.assertIsInstance(devices, list)
        self.assertGreater(len(devices), 0)

        # Test finding specific device
        success = self.core.find_spectrometer_by_serial(self.device_serial)
        print(f"   Find specific device: {success}")
        self.assertTrue(success)

        # Test switching to our device
        success = self.core.switch_to_spectrometer(self.device_serial)
        print(f"   Switch to device {self.device_serial}: {success}")
        self.assertTrue(success)

        # Test finding device by serial
        success = self.core.find_spectrometer_by_serial(self.device_serial)
        print(f"   Find device by serial: {success}")
        self.assertTrue(success)

    def test_device_connection(self) -> None:
        """Test device connection functions."""
        print("\n🔌 Testing device connection...")

        # Test opening device by serial
        success = self.core.open_spectrometer_by_serial(self.device_serial)
        print(f"   Open device by serial: {success}")
        self.assertTrue(success)

        # Test initializing device by serial
        init_result = self.core.initialize_by_serial(self.device_serial)
        print(f"   Initialize device by serial: {init_result}")
        self.assertEqual(init_result, 0)

        # Test closing device by serial
        success = self.core.close_spectrometer_by_serial(self.device_serial)
        print(f"   Close device by serial: {success}")
        self.assertTrue(success)

        # Reopen for other tests
        self.core.open_spectrometer_by_serial(self.device_serial)
        self.core.initialize_by_serial(self.device_serial)

    def test_product_information(self) -> None:
        """Test product information functions."""
        print("\n📋 Testing product information...")

        # Test getting product name
        product_name = self.core.get_product_name()
        print(f"   Product name: {product_name}")
        self.assertIsNotNone(product_name)
        self.assertIsInstance(product_name, str)

        # Test getting product name by serial
        product_name_serial = self.core.get_product_name_by_serial(self.device_serial)
        print(f"   Product name by serial: {product_name_serial}")
        self.assertIsNotNone(product_name_serial)
        self.assertIsInstance(product_name_serial, str)

        # Test getting product date
        product_date = self.core.get_product_date()
        print(f"   Product date: {product_date}")
        self.assertIsNotNone(product_date)
        self.assertIsInstance(product_date, str)

        # Test getting product serial
        product_serial = self.core.get_product_serial()
        print(f"   Product serial: {product_serial}")
        self.assertIsNotNone(product_serial)
        self.assertIsInstance(product_serial, str)

    def test_device_attributes(self) -> None:
        """Test device attributes functions."""
        print("\n⚙️ Testing device attributes...")

        # Test getting attributes
        attributes = self.core.get_spectrometer_attributes()
        print(f"   Device attributes: {attributes}")
        self.assertIsInstance(attributes, int)

        # Test getting attributes by serial
        attributes_serial = self.core.get_spectrometer_attributes_by_serial(self.device_serial)
        print(f"   Device attributes by serial: {attributes_serial}")
        self.assertIsInstance(attributes_serial, int)

    def test_device_management(self) -> None:
        """Test device management functions."""
        print("\n🔧 Testing device management...")

        # Test opening device by serial
        success = self.core.open_spectrometer_by_serial(self.device_serial)
        print(f"   Open device by serial: {success}")
        self.assertTrue(success)

        # Test initializing device by serial
        init_result = self.core.initialize_by_serial(self.device_serial)
        print(f"   Initialize device by serial: {init_result}")
        self.assertEqual(init_result, 0)

        # Test closing device by serial
        success = self.core.close_spectrometer_by_serial(self.device_serial)
        print(f"   Close device by serial: {success}")
        self.assertTrue(success)

        # Reopen for other tests
        self.core.open_spectrometer_by_serial(self.device_serial)
        self.core.initialize_by_serial(self.device_serial)

    def test_multiple_device_operations(self) -> None:
        """Test operations with multiple devices (if available)."""
        print("\n👥 Testing multiple device operations...")

        devices = self.core.find_all_spectrometers()
        print(f"   Total devices available: {len(devices)}")

        if len(devices) > 1:
            # Test with second device
            second_device = devices[1]
            print(f"   Testing with second device: {second_device}")

            # Try to open second device
            success = self.core.open_spectrometer_by_serial(second_device)
            print(f"   Open second device: {success}")

            if success:
                # Test product info for second device
                product_name = self.core.get_product_name_by_serial(second_device)
                print(f"   Second device product: {product_name}")

                # Close second device
                self.core.close_spectrometer_by_serial(second_device)
        else:
            print("   Only one device available - skipping multi-device tests")

    def test_device_serial_validation(self) -> None:
        """Test device operations with invalid serial numbers."""
        print("\n❌ Testing device serial validation...")

        # Test with invalid serial
        invalid_serial = "INVALID_SERIAL_12345"

        # Test finding invalid device
        success = self.core.find_spectrometer_by_serial(invalid_serial)
        print(f"   Find invalid device: {success}")
        # This might return False or raise an exception depending on implementation

        # Test opening invalid device
        try:
            success = self.core.open_spectrometer_by_serial(invalid_serial)
            print(f"   Open invalid device: {success}")
            # Should return False
        except Exception as e:
            print(f"   Open invalid device exception: {e}")

    def test_device_initialization_status(self) -> None:
        """Test device initialization status functions."""
        print("\n✅ Testing device initialization status...")

        # Test initialize all
        init_result = self.core.initialize_all()
        print(f"   Initialize all devices: {init_result}")
        self.assertIsInstance(init_result, int)

        # Test individual device initialization
        init_result = self.core.initialize_by_serial(self.device_serial)
        print(f"   Initialize device {self.device_serial}: {init_result}")
        self.assertEqual(init_result, 0)


if __name__ == '__main__':
    unittest.main()
