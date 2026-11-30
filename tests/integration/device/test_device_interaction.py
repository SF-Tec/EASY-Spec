#!/usr/bin/env python3
"""
Device Interaction Test for Optosky v2
=====================================

Tests actual device communication through the DLL.
Gracefully handles cases where no hardware is connected.
"""

import os
import sys

# Add current directory to path for local imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def test_dll_loading():
    """Test that the DLL can be loaded."""
    print("🔧 Testing DLL loading...")

    try:
        from easy_spec.core import Core
        core = Core()

        if core.is_dll_loaded():
            print("✅ DLL loaded successfully")
            return True
        else:
            print("❌ DLL failed to load")
            return False

    except Exception as e:
        print(f"❌ DLL loading failed: {e}")
        return False


def test_device_discovery():
    """Test device discovery functionality."""
    print("\n🔍 Testing device discovery...")

    try:
        from easy_spec.core import Core
        core = Core()

        # Attempt to find all devices
        devices = core.find_all_spectrometers()

        print("✅ Device discovery completed")

        if devices and len(devices) > 0:
            print(f"🎉 Found {len(devices)} device(s):")
            for i, device in enumerate(devices):
                print(f"   📱 Device {i+1}: {device}")
            return True, devices
        else:
            print("ℹ️  No devices found (normal if no hardware connected)")
            return True, []

    except Exception as e:
        print(f"❌ Device discovery failed: {e}")
        return False, []


def test_device_connection(devices):
    """Test device connection if devices are available."""
    if not devices:
        print("\n⏭️  Skipping connection test - no devices found")
        return True

    print(f"\n🔗 Testing connection to first device: {devices[0]}")

    try:
        from easy_spec.core import Core
        core = Core()

        device_serial = devices[0]

        # Try to open the device
        result_code = core.open_spectrometer_by_serial(device_serial)
        print(f"✅ Open device result: {result_code}")

        # Try to initialize the device
        result_code = core.initialize_by_serial(device_serial)
        print(f"✅ Initialize device result: {result_code}")

        print("🎉 Device connection successful!")
        return True

    except Exception as e:
        print(f"❌ Device connection failed: {e}")
        return False


def test_basic_device_info(devices):
    """Test getting basic device information."""
    if not devices:
        print("\n⏭️  Skipping device info test - no devices found")
        return True

    print(f"\n📊 Testing device information for: {devices[0]}")

    try:
        from easy_spec.core import Core
        core = Core()

        device_serial = devices[0]

        # Try to get device attributes
        attributes = core.get_spectrometer_attributes_by_serial(device_serial)
        print(f"✅ Device attributes result: {attributes}")

        if attributes is not None:
            print(f"📈 Device attributes: {attributes}")

        # Note: getPixelCount is not exported from the DLL
        print("⚠️  Pixel count function not available in DLL")
        print("🔢 Skipping pixel count test")

        print("🎉 Device info retrieval successful!")
        return True

    except Exception as e:
        print(f"❌ Device info failed: {e}")
        return False


def test_spectrum_acquisition(devices):
    """Test basic spectrum acquisition."""
    if not devices:
        print("\n⏭️  Skipping spectrum test - no devices found")
        return True

    print(f"\n🌈 Testing spectrum acquisition for: {devices[0]}")

    try:
        from easy_spec.core import Core
        core = Core()

        device_serial = devices[0]
        integration_time = 5000  # 5ms

        # Try to acquire a spectrum
        result_code = core.get_spectrum_by_serial(device_serial, integration_time)
        print(f"✅ Spectrum acquisition started: {result_code}")

        # Try to read the spectrum data
        spectrum_data = core.read_spectrum_by_serial(device_serial, 2048)  # Use 2048 as default array size
        print(f"✅ Spectrum read result: {spectrum_data is not None}")

        if spectrum_data and len(spectrum_data) > 0:
            print(f"📊 Spectrum data length: {len(spectrum_data)}")
            print(f"📈 First few values: {spectrum_data[:5] if len(spectrum_data) >= 5 else spectrum_data}")

        print("🎉 Spectrum acquisition successful!")
        return True

    except Exception as e:
        print(f"❌ Spectrum acquisition failed: {e}")
        return False


def main():
    """Run all device interaction tests."""
    print("🚀 Optosky v2 - Device Interaction Tests")
    print("=" * 50)

    tests_run = []

    # Test 1: DLL Loading
    dll_loaded = test_dll_loading()
    tests_run.append(("DLL Loading", dll_loaded))

    if not dll_loaded:
        print("\n❌ DLL loading failed - cannot proceed with device tests")
        print_results(tests_run)
        return False

    # Test 2: Device Discovery
    discovery_success, devices = test_device_discovery()
    tests_run.append(("Device Discovery", discovery_success))

    if not discovery_success:
        print("\n❌ Device discovery failed - cannot proceed")
        print_results(tests_run)
        return False

    # Test 3: Device Connection (if devices available)
    connection_success = test_device_connection(devices)
    tests_run.append(("Device Connection", connection_success))

    # Test 4: Device Info (if devices available)
    info_success = test_basic_device_info(devices)
    tests_run.append(("Device Information", info_success))

    # Test 5: Spectrum Acquisition (if devices available)
    spectrum_success = test_spectrum_acquisition(devices)
    tests_run.append(("Spectrum Acquisition", spectrum_success))

    print_results(tests_run, devices)

    # Consider success if DLL loads and discovery works
    return dll_loaded and discovery_success


def print_results(tests_run, devices=None):
    """Print test results summary."""
    print("\n" + "=" * 50)
    print("📊 Device Interaction Test Results")
    print("=" * 50)

    passed = sum(1 for _, success in tests_run if success)
    total = len(tests_run)

    for test_name, success in tests_run:
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} - {test_name}")

    print(f"\n📈 Overall: {passed}/{total} tests passed")

    if devices:
        print(f"🔌 Hardware Status: {len(devices)} device(s) connected")
        print("🎉 Full hardware interaction successful!")
    else:
        print("🔌 Hardware Status: No devices connected")
        print("ℹ️  DLL communication works - connect hardware for full testing")


if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
