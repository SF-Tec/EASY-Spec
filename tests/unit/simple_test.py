#!/usr/bin/env python3
"""
Simple test for Optosky v2 foundation - basic imports and CFFI setup.
"""

import os
import sys

# Add current directory to path for local imports
sys.path.insert(0, os.path.dirname(__file__))

def test_basic_imports():
    """Test basic module imports work."""
    print("🔧 Testing basic imports...")

    try:
        from cffi import FFI
        print("✅ CFFI import successful")

        import numpy as np
        print("✅ NumPy import successful")

        return True
    except Exception as e:
        print(f"❌ Basic imports failed: {e}")
        return False

def test_dll_path():
    """Test DLL path resolution."""
    print("\n📁 Testing DLL path...")

    try:
        from easy_spec.util.get_optosky_dll_path import get_optosky_dll_path
        dll_path = get_optosky_dll_path()
        print(f"✅ DLL path resolved: {dll_path}")

        if os.path.exists(dll_path):
            print("✅ DLL file found")
        else:
            print("⚠️ DLL file not found (expected without hardware)")

        return True
    except Exception as e:
        print(f"❌ DLL path test failed: {e}")
        return False

def test_cffi_setup():
    """Test CFFI basic setup."""
    print("\n⚙️ Testing CFFI setup...")

    try:
        from cffi import FFI
        ffi = FFI()

        # Test basic CFFI functionality
        ffi.cdef("int test_function(int x);")
        print("✅ CFFI function definition works")

        # Test type creation
        int_ptr = ffi.new("int *")
        print("✅ CFFI memory allocation works")

        return True
    except Exception as e:
        print(f"❌ CFFI setup failed: {e}")
        return False

def test_project_structure():
    """Test project file structure."""
    print("\n📂 Testing project structure...")

    # Check for files relative to parent directory when run as subprocess  
    parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    current_dir = os.getcwd()
    
    expected_files = [
        "easy_spec/core/__init__.py",
        "easy_spec/core/core_base.py", 
        "easy_spec/util/__init__.py",
        "easy_spec/util/get_optosky_dll_path.py",
        "pyproject.toml"
    ]
    
    # Check in both current directory and parent directory
    base_paths = [current_dir, parent_dir]

    missing_files = []
    for file_path in expected_files:
        found = False
        for base_path in base_paths:
            full_path = os.path.join(base_path, file_path)
            if os.path.exists(full_path):
                print(f"✅ Found: {file_path}")
                found = True
                break
        
        if not found:
            print(f"❌ Missing: {file_path}")
            missing_files.append(file_path)

    return len(missing_files) == 0

def main():
    """Run simple foundation tests."""
    print("🚀 Optosky v2 - Simple Foundation Test")
    print("=" * 45)

    tests = [
        test_basic_imports,
        test_dll_path,
        test_cffi_setup,
        test_project_structure
    ]

    passed = 0
    for test in tests:
        if test():
            passed += 1

    print("\n" + "=" * 45)
    print(f"📊 Results: {passed}/{len(tests)} tests passed")

    if passed == len(tests):
        print("🎉 Foundation basics work!")
        print("📝 Next: Fix imports for full Core class test")
    else:
        print("⚠️ Some foundation issues found")

    return passed == len(tests)

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
