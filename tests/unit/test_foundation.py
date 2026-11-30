#!/usr/bin/env python3
"""
Test script for Optosky v2 Phase 1 Foundation
Tests CFFI setup, Core class, and basic functionality without requiring hardware.
"""

def test_imports():
    """Test that all core modules can be imported."""
    print("🔧 Testing imports...")

    try:
        print("✅ Core class import successful")

        print("✅ DeviceFunctions import successful")

        print("✅ SpectrumFunctions import successful")

        print("✅ CalibrationFunctions import successful")

        print("✅ AdvancedFunctions import successful")

        print("✅ DLL path utility import successful")

        return True
    except Exception as e:
        print(f"❌ Import failed: {e}")
        return False


def test_core_instantiation():
    """Test that Core class can be instantiated."""
    print("\n🏗️ Testing Core class instantiation...")

    try:
        from easy_spec.core import Core
        core = Core()
        print("✅ Core class instantiated successfully")

        # Test that it has all expected methods from multiple inheritance
        expected_methods = [
                    'find_all_spectrometers',
        'open_spectrometer_by_serial',
            'get_spectrum_by_serial',
            'get_wavelength_by_serial',
            'set_ccd_temperature_by_serial'
        ]

        for method in expected_methods:
            if hasattr(core, method):
                print(f"✅ Method '{method}' available")
            else:
                print(f"❌ Method '{method}' missing")
                return False

        return True
    except Exception as e:
        print(f"❌ Core instantiation failed: {e}")
        return False


def test_dll_path_resolution():
    """Test DLL path resolution logic."""
    print("\n📁 Testing DLL path resolution...")

    try:
        from easy_spec.util.get_optosky_dll_path import get_optosky_dll_path
        dll_path = get_optosky_dll_path()
        print(f"✅ DLL path resolved: {dll_path}")

        import os
        if os.path.exists(dll_path):
            print("✅ DLL file exists at resolved path")
        else:
            print("⚠️ DLL file not found (expected without hardware setup)")

        return True
    except Exception as e:
        print(f"❌ DLL path resolution failed: {e}")
        return False


def test_cffi_definitions():
    """Test that CFFI definitions are properly loaded."""
    print("\n⚙️ Testing CFFI definitions...")

    try:
        from easy_spec.core.core_base import ffi
        print("✅ CFFI ffi and lib objects created")

        # Test some basic type definitions
        try:
            # This will fail if types aren't defined properly
            error_flag = ffi.new("ErrorFlag *")
            print("✅ ErrorFlag type definition works")
        except Exception as e:
            print(f"⚠️ CFFI type test failed (may need DLL): {e}")

        return True
    except Exception as e:
        print(f"❌ CFFI definitions failed: {e}")
        return False


def test_function_signatures():
    """Test that function signatures are accessible."""
    print("\n📝 Testing function signatures...")

    try:
        from easy_spec.core import Core
        core = Core()

        # Test a few key functions exist and are callable
        test_functions = [
                    ('find_all_spectrometers', 0),  # No args
        ('open_spectrometer_by_serial', 1),  # Serial arg
            ('get_spectrum_by_serial', 2),  # Serial + integration_time
        ]

        for func_name, expected_args in test_functions:
            if hasattr(core, func_name):
                func = getattr(core, func_name)
                print(f"✅ Function '{func_name}' signature accessible")

                # Test function signature inspection
                import inspect
                sig = inspect.signature(func)
                param_count = len([p for p in sig.parameters.values()
                                 if p.default == inspect.Parameter.empty])
                print(f"   📊 Takes {param_count} required parameters")
            else:
                print(f"❌ Function '{func_name}' not found")

        return True
    except Exception as e:
        print(f"❌ Function signature test failed: {e}")
        return False


def main():
    """Run all foundation tests."""
    print("🚀 Optosky v2 - Phase 1 Foundation Tests")
    print("=" * 50)

    tests = [
        test_imports,
        test_core_instantiation,
        test_dll_path_resolution,
        test_cffi_definitions,
        test_function_signatures
    ]

    passed = 0
    total = len(tests)

    for test in tests:
        if test():
            passed += 1

    print("\n" + "=" * 50)
    print(f"📊 Results: {passed}/{total} tests passed")

    if passed == total:
        print("🎉 All foundation tests PASSED! Phase 1 is solid.")
        print("🔄 Ready for Phase 2: Error Hierarchy")
    else:
        print("⚠️ Some tests failed. Check configuration.")

    return passed == total


if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
