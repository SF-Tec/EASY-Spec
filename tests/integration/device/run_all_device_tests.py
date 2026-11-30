"""
Device Test Runner for EASY-Spec
=============================

Specialized test runner for hardware-dependent device tests.
Provides comprehensive device validation, connection testing, and detailed reporting.
"""

import os
import sys
import time
import unittest
from pathlib import Path
from typing import Any, Dict, List

# Add parent directories to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))))

from easy_spec.core import Core


class DeviceTestRunner:
    """Specialized test runner for device-dependent tests."""

    def __init__(self) -> None:
        self.test_root = Path(__file__).parent
        self.results: Dict[str, Any] = {}
        self.device_info: Dict[str, Any] = {}

    def check_device_availability(self) -> bool:
        """
        Comprehensive device availability check.
        
        Returns:
            bool: True if devices are available and accessible
        """
        print("🔍 DEVICE AVAILABILITY CHECK")
        print("=" * 50)

        try:
            core = Core()

            # Check DLL loading
            if not core.is_dll_loaded():
                print("❌ DLL not loaded - cannot proceed with device tests")
                return False

            print("✅ DLL loaded successfully")

            # Discover devices
            devices = core.find_all_spectrometers()
            print(f"📱 Devices found: {len(devices)}")

            if not devices:
                print("⚠️  No devices detected")
                print("   - Check USB connections")
                print("   - Verify device drivers")
                print("   - Ensure device is powered on")
                return False

            # Store device information
            self.device_info = {
                "count": len(devices),
                "serials": devices,
                "primary": devices[0] if devices else None
            }

            # Test connection to primary device
            primary_device = devices[0]
            print(f"🔗 Testing connection to primary device: {primary_device}")

            # Test device opening
            success = core.open_spectrometer_by_serial(primary_device)
            if not success:
                print(f"❌ Failed to open device {primary_device}")
                return False

            print("✅ Device opened successfully")

            # Test device initialization
            init_result = core.initialize_by_serial(primary_device)
            if init_result != 0:
                print(f"❌ Failed to initialize device {primary_device} (error: {init_result})")
                core.close_spectrometer_by_serial(primary_device)
                return False

            print("✅ Device initialized successfully")

            # Get device information
            try:
                print("   📋 Retrieving device information...")
                product_name = core.get_product_name_by_serial(primary_device)
                print(f"   ✅ Product name: {product_name}")

                try:
                    # Switch to device for single-device functions
                    print("   🔄 Switching to device for single-device functions...")
                    core.switch_to_spectrometer(primary_device)

                    product_date = core.get_product_date()
                    print(f"   ✅ Product date: {product_date}")
                except Exception as e:
                    print(f"   ⚠️  Could not get product date: {e}")
                    product_date = "Unknown"

                try:
                    attributes = core.get_spectrometer_attributes_by_serial(primary_device)
                    print(f"   ✅ Attributes: {attributes}")
                except Exception as e:
                    print(f"   ⚠️  Could not get attributes: {e}")
                    attributes = 0

                print("📋 Device Information:")
                print(f"   Product: {product_name}")
                print(f"   Date: {product_date}")
                print(f"   Attributes: {attributes}")

                self.device_info.update({
                    "product_name": product_name,
                    "product_date": product_date,
                    "attributes": attributes
                })

            except Exception as e:
                print(f"⚠️  Could not retrieve device information: {e}")
                print("   Continuing without device information...")

            # Clean up
            print("   🧹 Cleaning up device connection...")
            core.close_spectrometer_by_serial(primary_device)

            print("✅ Device availability check completed successfully")
            return True

        except Exception as e:
            print(f"❌ Device availability check failed: {e}")
            return False

    def discover_device_tests(self) -> List[str]:
        """
        Discover all device test files.
        
        Returns:
            List[str]: List of device test file paths
        """
        test_files = []

        # Find all test files in current directory
        for test_file in self.test_root.glob("test_*.py"):
            if test_file.name != "run_all_device_tests.py":
                test_files.append(str(test_file))

        return test_files

    def run_device_tests(self, verbose: bool = True) -> Dict[str, Any]:
        """
        Run all device tests with comprehensive reporting.
        
        Args:
            verbose: Whether to print detailed output
            
        Returns:
            Dict[str, Any]: Test results summary
        """
        print("\n🧪 DEVICE TEST EXECUTION")
        print("=" * 50)

        # Check device availability first
        if not self.check_device_availability():
            return {
                "success": False,
                "tests_run": 0,
                "errors": 1,
                "failures": 0,
                "skipped": 0,
                "duration": 0,
                "reason": "No devices available"
            }

        start_time = time.time()
        test_files = self.discover_device_tests()

        if not test_files:
            print("❌ No device test files found")
            return {
                "success": False,
                "tests_run": 0,
                "errors": 1,
                "failures": 0,
                "skipped": 0,
                "duration": 0,
                "reason": "No test files found"
            }

        print(f"📁 Found {len(test_files)} device test file(s):")
        for test_file in test_files:
            print(f"   📄 {Path(test_file).name}")

        # Run tests using unittest
        loader = unittest.TestLoader()
        suite = unittest.TestSuite()

        for test_file in test_files:
            try:
                # Import the test module directly
                test_file_path = Path(test_file)
                module_name = test_file_path.stem

                # Add the current directory to sys.path for imports
                import sys
                sys.path.insert(0, str(self.test_root))

                # Import the test module
                import importlib.util
                spec = importlib.util.spec_from_file_location(module_name, test_file)
                if spec is None or spec.loader is None:
                    raise ImportError(f"Could not create module spec for {test_file}")
                module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(module)

                # Load tests from the module
                tests = loader.loadTestsFromModule(module)
                suite.addTests(tests)

                print(f"   ✅ Loaded tests from {test_file_path.name}")

            except Exception as e:
                print(f"❌ Error loading tests from {test_file}: {e}")

        # Run tests
        runner = unittest.TextTestRunner(verbosity=2 if verbose else 1)
        result = runner.run(suite)

        end_time = time.time()
        duration = end_time - start_time

        # Compile results
        results = {
            "success": result.wasSuccessful(),
            "tests_run": result.testsRun,
            "errors": len(result.errors),
            "failures": len(result.failures),
            "skipped": len(result.skipped) if hasattr(result, 'skipped') else 0,
            "duration": duration,
            "test_files": test_files,
            "device_info": self.device_info
        }

        self._print_device_summary(results)
        return results

    def _print_device_summary(self, results: Dict[str, Any]) -> None:
        """Print comprehensive device test results summary."""
        print("\n" + "=" * 60)
        print("📊 DEVICE TEST SUMMARY")
        print("=" * 60)

        # Device information
        if self.device_info:
            print("🔌 Hardware Status:")
            print(f"   Devices Connected: {self.device_info.get('count', 0)}")
            print(f"   Primary Device: {self.device_info.get('primary', 'None')}")
            if 'product_name' in self.device_info:
                print(f"   Product: {self.device_info['product_name']}")
            if 'product_date' in self.device_info:
                print(f"   Date: {self.device_info['product_date']}")

        # Test results
        print("\n📈 Test Results:")
        print(f"   ✅ Tests Run: {results['tests_run']}")
        print(f"   ❌ Errors: {results['errors']}")
        print(f"   ⚠️  Failures: {results['failures']}")
        print(f"   ⏭️  Skipped: {results['skipped']}")
        print(f"   ⏱️  Duration: {results['duration']:.2f}s")
        print(f"   🎯 Success: {'✅ PASSED' if results['success'] else '❌ FAILED'}")

        # Detailed error reporting
        if results['errors'] > 0 or results['failures'] > 0:
            print("\n🔍 Issues Found:")
            if results['errors'] > 0:
                print(f"   ❌ {results['errors']} test(s) had errors")
            if results['failures'] > 0:
                print(f"   ⚠️  {results['failures']} test(s) failed")

        # Recommendations
        print("\n💡 Recommendations:")
        if results['success']:
            print("   🎉 All device tests passed!")
            print("   ✅ Hardware is functioning correctly")
            print("   🚀 Ready for production use")
        else:
            if results['errors'] > 0:
                print("   🔧 Check device connections and drivers")
            if results['failures'] > 0:
                print("   🛠️  Review failing test implementations")
            print("   ⚠️  Hardware may need attention")

        print("=" * 60)

    def run_specific_device_test(self, test_name: str, verbose: bool = True) -> Dict[str, Any]:
        """
        Run a specific device test.
        
        Args:
            test_name: Name of the test file (without .py extension)
            verbose: Whether to print detailed output
            
        Returns:
            Dict[str, Any]: Test results
        """
        print(f"\n🎯 RUNNING SPECIFIC DEVICE TEST: {test_name}")
        print("=" * 50)

        # Check device availability
        if not self.check_device_availability():
            return {
                "success": False,
                "tests_run": 0,
                "errors": 1,
                "failures": 0,
                "skipped": 0,
                "duration": 0,
                "reason": "No devices available"
            }

        test_file = self.test_root / f"{test_name}.py"

        if not test_file.exists():
            print(f"❌ Test file not found: {test_file}")
            return {
                "success": False,
                "tests_run": 0,
                "errors": 1,
                "failures": 0,
                "skipped": 0,
                "duration": 0,
                "reason": f"Test file not found: {test_file}"
            }

        start_time = time.time()

        # Run specific test
        loader = unittest.TestLoader()
        suite = loader.discover(
            start_dir=str(self.test_root),
            pattern=f"{test_name}.py",
            top_level_dir=str(self.test_root.parent.parent.parent)
        )

        runner = unittest.TextTestRunner(verbosity=2 if verbose else 1)
        result = runner.run(suite)

        end_time = time.time()
        duration = end_time - start_time

        results = {
            "success": result.wasSuccessful(),
            "tests_run": result.testsRun,
            "errors": len(result.errors),
            "failures": len(result.failures),
            "skipped": len(result.skipped) if hasattr(result, 'skipped') else 0,
            "duration": duration,
            "test_file": str(test_file),
            "device_info": self.device_info
        }

        self._print_device_summary(results)
        return results


def main() -> None:
    """Main device test runner entry point."""
    import argparse

    parser = argparse.ArgumentParser(description="Run EASY-Spec device tests")
    parser.add_argument(
        "--test", "-t",
        type=str,
        help="Run specific device test (without .py extension)"
    )
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Verbose output"
    )
    parser.add_argument(
        "--check-only",
        action="store_true",
        help="Only check device availability"
    )

    args = parser.parse_args()

    runner = DeviceTestRunner()

    if args.check_only:
        success = runner.check_device_availability()
        sys.exit(0 if success else 1)

    if args.test:
        results = runner.run_specific_device_test(args.test, args.verbose)
    else:
        results = runner.run_device_tests(args.verbose)

    exit_code = 0 if results["success"] else 1
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
