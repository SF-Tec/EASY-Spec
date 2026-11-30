"""
Device-interaction test suite for calibration_functions module.
Tests wavelength calibration, pixel information, and data processing with actual hardware.
"""

import os
import sys
import unittest
from typing import ClassVar

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from easy_spec.core import Core


class TestCalibrationFunctionsDevice(unittest.TestCase):
    """Test calibration functions with actual device - wavelength, pixel info, data processing."""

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

    def test_wavelength_calibration(self) -> None:
        """Test wavelength calibration functions."""
        print("\n📏 Testing wavelength calibration...")

        # Test getting wavelength for different CCD sizes
        ccd_sizes = [2048, 3648, 4096]  # Common CCD sizes

        for ccd_size in ccd_sizes:
            wavelengths = self.core.get_wavelength_by_serial(self.device_serial, ccd_size)
            print(f"   Wavelengths for CCD size {ccd_size}: {len(wavelengths) if wavelengths else 0} points")
            self.assertIsNotNone(wavelengths)
            self.assertIsInstance(wavelengths, list)

            if wavelengths:
                print(f"   Range: {wavelengths[0]:.1f} - {wavelengths[-1]:.1f} nm")
                self.assertGreater(len(wavelengths), 0)
                self.assertIsInstance(wavelengths[0], float)

    def test_pixel_information(self) -> None:
        """Test pixel information functions."""
        print("\n📊 Testing pixel information...")

        # Test getting used pixel start
        start_pixel = self.core.get_used_pixel_start()
        print(f"   Used pixel start: {start_pixel}")
        self.assertIsInstance(start_pixel, int)
        self.assertGreaterEqual(start_pixel, 0)

        # Test getting used pixel end
        end_pixel = self.core.get_used_pixel_end()
        print(f"   Used pixel end: {end_pixel}")
        self.assertIsInstance(end_pixel, int)
        self.assertGreaterEqual(end_pixel, start_pixel)

    def test_data_processing(self) -> None:
        """Test data processing function."""
        print("\n🔄 Testing data processing...")

        # Create some test data (simulated spectrum)
        test_data = [100, 150, 200, 180, 120] * 400  # 2000 points

        # Test processing with different parameters
        smooth_level = 1
        deduct_dark = True
        nonlinear_correct = True
        shape_calibration = True

        processed_data = self.core.process_data(
            test_data, smooth_level, deduct_dark, nonlinear_correct, shape_calibration
        )
        print(f"   Processed data: {len(processed_data) if processed_data else 0} points")
        self.assertIsNotNone(processed_data)
        self.assertIsInstance(processed_data, list)

        if processed_data:
            self.assertIsInstance(processed_data[0], float)

    def test_wavelength_range(self) -> None:
        """Test wavelength calibration across different ranges."""
        print("\n📏 Testing wavelength ranges...")

        # Test with a standard CCD size
        ccd_size = 2048
        wavelengths = self.core.get_wavelength_by_serial(self.device_serial, ccd_size)

        if wavelengths and len(wavelengths) > 0:
            print(f"   Wavelength range: {wavelengths[0]:.1f} - {wavelengths[-1]:.1f} nm")
            print(f"   Number of points: {len(wavelengths)}")

            # Check that wavelengths are in reasonable range
            self.assertGreater(wavelengths[0], 100)  # Should be > 100nm
            self.assertLess(wavelengths[-1], 2000)   # Should be < 2000nm

            # Check that wavelengths are monotonically increasing
            for i in range(1, len(wavelengths)):
                self.assertGreater(wavelengths[i], wavelengths[i-1])

    def test_pixel_range_validation(self) -> None:
        """Test that pixel range is valid."""
        print("\n📊 Testing pixel range validation...")

        start_pixel = self.core.get_used_pixel_start()
        end_pixel = self.core.get_used_pixel_end()

        print(f"   Pixel range: {start_pixel} - {end_pixel}")
        print(f"   Total pixels: {end_pixel - start_pixel + 1}")

        # Validate pixel range
        self.assertGreaterEqual(start_pixel, 0)
        self.assertGreater(end_pixel, start_pixel)
        self.assertLess(end_pixel, 10000)  # Reasonable upper limit

    def test_data_processing_options(self) -> None:
        """Test data processing with different option combinations."""
        print("\n🔄 Testing data processing options...")

        # Create test data
        test_data = [100, 150, 200, 180, 120] * 200  # 1000 points

        # Test different processing combinations
        options = [
            (1, True, True, True),   # All options enabled
            (0, False, False, False), # No processing
            (2, True, False, True),   # Smooth + dark + shape
            (1, False, True, False),  # Smooth + nonlinear only
        ]

        for smooth, dark, nonlinear, shape in options:
            processed = self.core.process_data(test_data, smooth, dark, nonlinear, shape)
            print(f"   Options (smooth={smooth}, dark={dark}, nonlinear={nonlinear}, shape={shape}): "
                  f"{len(processed) if processed else 0} points")
            self.assertIsNotNone(processed)


if __name__ == '__main__':
    unittest.main()
