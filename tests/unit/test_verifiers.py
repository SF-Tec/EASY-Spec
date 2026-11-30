#!/usr/bin/env python3
"""
Verifiers Test for Optosky v2
=============================

Tests the validation and error handling functionality in optosky_verifiers.py.
Validates that all verifiers work correctly with various inputs.
"""

import os
import sys

# Add parent directory to path for local imports (works with uv run)
parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)

# Also add current directory to path
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)


def test_verifier_imports():
    """Test that all verifiers can be imported."""
    print("🔧 Testing verifier imports...")
    
    try:
        import optosky_verifiers as verify
        
        # Check that all expected verifiers are available
        expected_verifiers = [
            'verify_serial_number',
            'verify_spectrometer_list',
            'verify_spectrometer_connection_result',
            'verify_spectrometer_close_result',
            'verify_spectrometer_initialization_result',
            'verify_product_name',
            'verify_integration_time',
            'verify_spectrum_acquisition_result',
            'verify_spectrum_ready_flag',
            'verify_spectrum_data',
            'verify_averaging_count',
            'verify_temperature_setting',
            'verify_temperature_result',
            'verify_temperature_data',
            'verify_wavelength_data',
            'verify_pixel_count',
            'verify_pixel_range',
            'verify_trigger_integration_time',
            'verify_trigger_result',
            'verify_gpio_enable_data',
            'verify_gpio_result',
            'verify_timeout',
            'verify_data_processing_options',
        ]
        
        missing_verifiers = []
        for verifier in expected_verifiers:
            if hasattr(verify, verifier):
                print(f"✅ {verifier} available")
            else:
                print(f"❌ {verifier} missing")
                missing_verifiers.append(verifier)
        
        if missing_verifiers:
            print(f"❌ Missing verifiers: {missing_verifiers}")
            return False
        
        print(f"✅ All {len(expected_verifiers)} verifiers imported successfully")
        return True
        
    except Exception as e:
        print(f"❌ Verifier import failed: {e}")
        print(f"   Python path: {sys.path[:3]}...")  # Show first few path entries for debugging
        return False


def test_serial_number_verifier():
    """Test serial number validation."""
    print("\n🔢 Testing serial number verifier...")
    
    try:
        import optosky_verifiers as verify
        from easy_spec.errors import OptoskyConfigurationError
        
        # Valid serial numbers
        valid_serials = [
            "TEST123",
            "DEV_001",
            "SPEC-456",
            "A1B2C3D4",
            "LONG_DEVICE_NAME_OK",
            "1234567890123456",  # 16 chars
            "ABCD",  # 4 chars minimum
        ]
        
        print("  ✅ Testing valid serial numbers...")
        for serial in valid_serials:
            try:
                result = verify.verify_serial_number(serial)
                print(f"     ✅ '{serial}' -> '{result}'")
            except Exception as e:
                print(f"     ❌ '{serial}' failed: {e}")
                return False
        
        # Invalid serial numbers
        invalid_serials = [
            "",
            "   ",
            "ABC",  # Too short
            "A" * 25,  # Too long
            "TEST!",  # Invalid character
            "TEST@123",  # Invalid character
            "TEST 123",  # Space not allowed
            123,  # Not a string
            None,  # None type
        ]
        
        print("  🚫 Testing invalid serial numbers...")
        for serial in invalid_serials:
            try:
                result = verify.verify_serial_number(serial)
                print(f"     ❌ '{serial}' should have failed but returned '{result}'")
                return False
            except OptoskyConfigurationError:
                print(f"     ✅ '{serial}' correctly rejected")
            except Exception as e:
                print(f"     ⚠️ '{serial}' failed with unexpected error: {e}")
        
        return True
        
    except Exception as e:
        print(f"❌ Serial number verifier test failed: {e}")
        return False


def test_integration_time_verifier():
    """Test integration time validation."""
    print("\n⏱️ Testing integration time verifier...")
    
    try:
        import optosky_verifiers as verify
        from easy_spec.errors import IntegrationTimeError
        
        # Valid integration times
        valid_times = [
            (1000, None, None),  # 1ms, no limits
            (10000, 1000, 60000),  # 10ms within limits
            (1000, 1000, 60000),  # At minimum
            (60000, 1000, 60000),  # At maximum
            (30000, 1000, 60000),  # Middle value
        ]
        
        print("  ✅ Testing valid integration times...")
        for time_val, min_time, max_time in valid_times:
            try:
                result = verify.verify_integration_time(time_val, min_time, max_time)
                print(f"     ✅ {time_val}µs (limits: {min_time}-{max_time}) -> {result}")
            except Exception as e:
                print(f"     ❌ {time_val}µs failed: {e}")
                return False
        
        # Invalid integration times
        invalid_times = [
            (0, 1000, 60000),  # Zero
            (-1000, 1000, 60000),  # Negative
            (500, 1000, 60000),  # Below minimum
            (100000, 1000, 60000),  # Above maximum
            ("10000", 1000, 60000),  # String
            (None, 1000, 60000),  # None
        ]
        
        print("  🚫 Testing invalid integration times...")
        for time_val, min_time, max_time in invalid_times:
            try:
                result = verify.verify_integration_time(time_val, min_time, max_time)
                print(f"     ❌ {time_val}µs should have failed but returned {result}")
                return False
            except IntegrationTimeError:
                print(f"     ✅ {time_val}µs correctly rejected")
            except Exception as e:
                print(f"     ⚠️ {time_val}µs failed with unexpected error: {e}")
        
        return True
        
    except Exception as e:
        print(f"❌ Integration time verifier test failed: {e}")
        return False


def test_spectrum_data_verifier():
    """Test spectrum data validation."""
    print("\n📊 Testing spectrum data verifier...")
    
    try:
        import optosky_verifiers as verify
        from easy_spec.errors import SpectrumDataNotReadyError, SpectrumReadError
        
        # Valid spectrum data
        valid_data = [
            [100.0, 200.0, 300.0, 400.0, 500.0],  # Float values
            [100, 200, 300, 400, 500],  # Integer values (converted to float)
            [0.0, 1000.5, 2000.7],  # Mixed values with decimals
            [0.0] * 1000,  # Large array of zeros
            [x * 10.5 for x in range(100)],  # Generated data
        ]
        
        print("  ✅ Testing valid spectrum data...")
        for i, data in enumerate(valid_data):
            try:
                result = verify.verify_spectrum_data(data, "TEST123")
                print(f"     ✅ Data set {i+1}: {len(data)} points -> {len(result)} points")
            except Exception as e:
                print(f"     ❌ Data set {i+1} failed: {e}")
                return False
        
        # Invalid spectrum data
        invalid_data = [
            (None, SpectrumDataNotReadyError),  # None data
            ([], SpectrumReadError),  # Empty list
            ("not_a_list", SpectrumReadError),  # Wrong type
            ([100, "invalid", 300], SpectrumReadError),  # Mixed types
            ([100, 200, -50], SpectrumReadError),  # Negative values
            ([100, None, 300], SpectrumReadError),  # None in data
        ]
        
        print("  🚫 Testing invalid spectrum data...")
        for data, expected_error in invalid_data:
            try:
                result = verify.verify_spectrum_data(data, "TEST123")
                print(f"     ❌ Invalid data should have failed: {data}")
                return False
            except expected_error:
                print(f"     ✅ Correctly rejected: {type(data).__name__}")
            except Exception as e:
                print(f"     ⚠️ Unexpected error for {type(data).__name__}: {e}")
        
        return True
        
    except Exception as e:
        print(f"❌ Spectrum data verifier test failed: {e}")
        return False


def test_temperature_verifier():
    """Test temperature validation."""
    print("\n🌡️ Testing temperature verifier...")
    
    try:
        import optosky_verifiers as verify
        from easy_spec.errors import TemperatureSetError, TemperatureReadError
        
        # Valid temperature settings
        valid_temps = [
            -50,  # Minimum typical
            -10,  # Common cooling
            0,    # Freezing point
            25,   # Room temperature
            60,   # Maximum typical
        ]
        
        print("  ✅ Testing valid temperature settings...")
        for temp in valid_temps:
            try:
                result = verify.verify_temperature_setting(temp)
                print(f"     ✅ {temp}°C -> {result}°C")
            except Exception as e:
                print(f"     ❌ {temp}°C failed: {e}")
                return False
        
        # Invalid temperature settings
        invalid_temps = [
            (-100, TemperatureSetError),  # Too cold
            (100, TemperatureSetError),   # Too hot
            ("25", TemperatureSetError),  # String
            (None, TemperatureSetError),  # None
            (25.5, TemperatureSetError),  # Float (expecting int)
        ]
        
        print("  🚫 Testing invalid temperature settings...")
        for temp, expected_error in invalid_temps:
            try:
                result = verify.verify_temperature_setting(temp)
                print(f"     ❌ {temp}°C should have failed but returned {result}")
                return False
            except expected_error:
                print(f"     ✅ {temp}°C correctly rejected")
            except Exception as e:
                print(f"     ⚠️ {temp}°C failed with unexpected error: {e}")
        
        # Test temperature data parsing
        print("  📊 Testing temperature data parsing...")
        valid_temp_data = [
            ("25.5", 25.5),
            ("-10.2", -10.2),
            ("0.0", 0.0),
            ("  15.7  ", 15.7),  # With whitespace
        ]
        
        for temp_str, expected in valid_temp_data:
            try:
                result = verify.verify_temperature_data(temp_str, "TEST123")
                if abs(result - expected) < 0.01:
                    print(f"     ✅ '{temp_str}' -> {result}°C")
                else:
                    print(f"     ❌ '{temp_str}' returned {result}, expected {expected}")
                    return False
            except Exception as e:
                print(f"     ❌ '{temp_str}' failed: {e}")
                return False
        
        return True
        
    except Exception as e:
        print(f"❌ Temperature verifier test failed: {e}")
        return False


def test_wavelength_verifier():
    """Test wavelength data validation."""
    print("\n📏 Testing wavelength verifier...")
    
    try:
        import optosky_verifiers as verify
        from easy_spec.errors import WavelengthCalibrationError
        
        # Valid wavelength data
        valid_wavelengths = [
            [200.0, 300.0, 400.0, 500.0, 600.0],  # Visible range
            [180.0, 200.0, 220.0],  # UV range
            [800.0, 900.0, 1000.0, 1100.0],  # NIR range
            [x for x in range(300, 800, 10)],  # Generated range 300-800nm
            [350.5 + i * 0.5 for i in range(100)],  # High resolution
        ]
        
        print("  ✅ Testing valid wavelength data...")
        for i, wavelengths in enumerate(valid_wavelengths):
            try:
                result = verify.verify_wavelength_data(wavelengths, "TEST123")
                print(f"     ✅ Set {i+1}: {len(wavelengths)} points, {result[0]:.1f}-{result[-1]:.1f}nm")
            except Exception as e:
                print(f"     ❌ Wavelength set {i+1} failed: {e}")
                return False
        
        # Invalid wavelength data
        invalid_wavelengths = [
            (None, WavelengthCalibrationError),  # None data
            ([], WavelengthCalibrationError),  # Empty list
            ("not_a_list", WavelengthCalibrationError),  # Wrong type
            ([50.0, 100.0], WavelengthCalibrationError),  # Below range
            ([3000.0, 4000.0], WavelengthCalibrationError),  # Above range
            ([500.0, 400.0, 600.0], WavelengthCalibrationError),  # Not ascending
            ([300.0, "invalid", 400.0], WavelengthCalibrationError),  # Invalid type
        ]
        
        print("  🚫 Testing invalid wavelength data...")
        for wavelengths, expected_error in invalid_wavelengths:
            try:
                result = verify.verify_wavelength_data(wavelengths, "TEST123")
                print(f"     ❌ Invalid wavelengths should have failed: {type(wavelengths).__name__}")
                return False
            except expected_error:
                print(f"     ✅ Correctly rejected: {type(wavelengths).__name__}")
            except Exception as e:
                print(f"     ⚠️ Unexpected error: {e}")
        
        return True
        
    except Exception as e:
        print(f"❌ Wavelength verifier test failed: {e}")
        return False


def test_gpio_and_trigger_verifiers():
    """Test GPIO and external trigger verifiers."""
    print("\n⚡ Testing GPIO and trigger verifiers...")
    
    try:
        import optosky_verifiers as verify
        from easy_spec.errors import GPIOError, ExternalTriggerError
        
        # Test GPIO enable data
        print("  🔌 Testing GPIO enable data...")
        valid_gpio = [0, 1, 0xFF, 0x1234, 0xFFFFFFFF]
        
        for gpio_val in valid_gpio:
            try:
                result = verify.verify_gpio_enable_data(gpio_val)
                print(f"     ✅ GPIO 0x{gpio_val:X} -> 0x{result:X}")
            except Exception as e:
                print(f"     ❌ GPIO 0x{gpio_val:X} failed: {e}")
                return False
        
        # Invalid GPIO data
        invalid_gpio = [
            (-1, GPIOError),  # Negative
            (0x100000000, GPIOError),  # Too large
            ("0xFF", GPIOError),  # String
            (None, GPIOError),  # None
        ]
        
        for gpio_val, expected_error in invalid_gpio:
            try:
                result = verify.verify_gpio_enable_data(gpio_val)
                print(f"     ❌ GPIO {gpio_val} should have failed")
                return False
            except expected_error:
                print(f"     ✅ GPIO {gpio_val} correctly rejected")
            except Exception as e:
                print(f"     ⚠️ GPIO {gpio_val} unexpected error: {e}")
        
        # Test trigger integration time
        print("  ⚡ Testing trigger integration time...")
        valid_trigger_times = [1000, 5000, 10000, 30000, 60000]
        
        for time_val in valid_trigger_times:
            try:
                result = verify.verify_trigger_integration_time(time_val)
                print(f"     ✅ Trigger {time_val}µs -> {result}µs")
            except Exception as e:
                print(f"     ❌ Trigger {time_val}µs failed: {e}")
                return False
        
        # Invalid trigger times
        invalid_trigger_times = [
            (500, ExternalTriggerError),    # Too short
            (100000, ExternalTriggerError), # Too long
            ("5000", ExternalTriggerError), # String
            (None, ExternalTriggerError),   # None
        ]
        
        for time_val, expected_error in invalid_trigger_times:
            try:
                result = verify.verify_trigger_integration_time(time_val)
                print(f"     ❌ Trigger {time_val}µs should have failed")
                return False
            except expected_error:
                print(f"     ✅ Trigger {time_val}µs correctly rejected")
            except Exception as e:
                print(f"     ⚠️ Trigger {time_val}µs unexpected error: {e}")
        
        return True
        
    except Exception as e:
        print(f"❌ GPIO and trigger verifier test failed: {e}")
        return False


def test_result_verifiers():
    """Test result validation verifiers."""
    print("\n📊 Testing result verifiers...")
    
    try:
        import optosky_verifiers as verify
        from easy_spec.errors import (SpectrometerOpenError, SpectrometerCloseError, SpectrometerInitializationError,
                          SpectrumAcquisitionError, SpectrumDataNotReadyError, TemperatureSetError, 
                          ExternalTriggerError, GPIOError)
        
        # Test device connection results
        print("  🔗 Testing device connection results...")
        
        # Valid results (should not raise exceptions)
        try:
            verify.verify_spectrometer_connection_result(0, True, "TEST123")
            print("     ✅ Valid connection result passed")
        except Exception as e:
            print(f"     ❌ Valid connection result failed: {e}")
            return False
        
        # Invalid results (should raise exceptions)
        invalid_connection_results = [
            (1, True, SpectrometerOpenError),   # Bad result code
            (0, False, SpectrometerOpenError),  # Bad success flag
            (-1, False, SpectrometerOpenError), # Both bad
        ]
        
        for result_code, success, expected_error in invalid_connection_results:
            try:
                verify.verify_spectrometer_connection_result(result_code, success, "TEST123")
                print(f"     ❌ Should have failed for result={result_code}, success={success}")
                return False
            except expected_error:
                print(f"     ✅ Correctly rejected result={result_code}, success={success}")
            except Exception as e:
                print(f"     ⚠️ Unexpected error: {e}")
        
        # Test spectrum ready flag
        print("  🌈 Testing spectrum ready flag...")
        
        # Test ready flag (should return True)
        try:
            result = verify.verify_spectrum_ready_flag(1, "TEST123")
            if result:
                print("     ✅ Ready flag (1) correctly returned True")
            else:
                print("     ❌ Ready flag (1) should return True")
                return False
        except Exception as e:
            print(f"     ❌ Ready flag (1) failed: {e}")
            return False
        
        # Test not ready flag (should raise exception)
        try:
            result = verify.verify_spectrum_ready_flag(0, "TEST123")
            print(f"     ❌ Not ready flag (0) should have raised exception, got {result}")
            return False
        except SpectrumDataNotReadyError:
            print("     ✅ Not ready flag (0) correctly raised exception")
        except Exception as e:
            print(f"     ⚠️ Not ready flag (0) unexpected error: {e}")
        
        return True
        
    except Exception as e:
        print(f"❌ Result verifier test failed: {e}")
        return False


def main():
    """Run all verifier tests."""
    print("🚀 Optosky v2 - Verifier Function Tests")
    print("=" * 50)
    
    tests = [
        ("Verifier Imports", test_verifier_imports),
        ("Serial Number Verifier", test_serial_number_verifier),
        ("Integration Time Verifier", test_integration_time_verifier),
        ("Spectrum Data Verifier", test_spectrum_data_verifier),
        ("Temperature Verifier", test_temperature_verifier),
        ("Wavelength Verifier", test_wavelength_verifier),
        ("GPIO and Trigger Verifiers", test_gpio_and_trigger_verifiers),
        ("Result Verifiers", test_result_verifiers),
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        try:
            if test_func():
                passed += 1
            else:
                print(f"\n❌ {test_name} FAILED")
        except Exception as e:
            print(f"\n❌ {test_name} CRASHED: {e}")
    
    print("\n" + "=" * 50)
    print("📊 Verifier Test Results")
    print("=" * 50)
    
    for i, (test_name, _) in enumerate(tests):
        status = "✅ PASS" if i < passed else "❌ FAIL"
        print(f"{status} - {test_name}")
    
    print(f"\n📈 Overall: {passed}/{total} verifier tests passed")
    
    if passed == total:
        print("🎉 All verifier tests PASSED! Validation system is solid.")
    else:
        print("⚠️ Some verifier tests failed. Check validation logic.")
    
    return passed == total


if __name__ == "__main__":
    success = main()
    exit(0 if success else 1) 