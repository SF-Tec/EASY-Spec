# EASY-Spec Test Suite Documentation

## Overview

The EASY-Spec test suite provides comprehensive validation of the entire spectrometer control system. Tests are designed to work both with and without connected hardware, providing software-only validation when no devices are available.

### Test Philosophy

- **Layered Testing**: Tests are organized in logical layers from foundation to integration
- **Hardware Independence**: Core functionality can be validated without physical devices
- **Graceful Degradation**: Hardware-dependent tests gracefully skip when no devices are connected
- **Comprehensive Coverage**: Every component from low-level DLL interaction to high-level APIs
- **Real-World Patterns**: Integration tests validate complete workflows and usage patterns

### Hardware vs Software Testing

- **Software-Only**: Import validation, object creation, error handling, parameter validation
- **Hardware-Required**: Device discovery, spectrum acquisition, temperature control, actual measurements
- **Automatic Detection**: Tests automatically detect available hardware and adjust behavior accordingly

## Test Organization

The test suite is organized in 4 layers, building from foundation to complete integration:

### Layer 1: Foundation Tests (Basic Setup)

#### `simple_test.py` - Simple Foundation Test

**Purpose**: Validates the most basic requirements for the system to function

- ✅ **Basic imports**: CFFI, NumPy, core dependencies
- ✅ **DLL path resolution**: Locates the Optosky driver DLL
- ✅ **CFFI setup**: Basic CFFI functionality and memory allocation
- ✅ **Project structure**: Verifies essential files and directories exist

**When to run**: First test to run when setting up a new environment
**Hardware required**: None
**Typical runtime**: < 1 second

#### `test_foundation.py` - Foundation & Core Test

**Purpose**: Validates the core CFFI-based architecture and multiple inheritance pattern

- ✅ **Core class creation**: Tests Core class instantiation with multiple inheritance
- ✅ **Method availability**: Verifies all expected methods from domain modules are accessible
- ✅ **CFFI integration**: Tests CFFI type definitions and function signatures
- ✅ **DLL loading**: Validates successful DLL loading and basic functionality

**When to run**: After basic setup validation
**Hardware required**: None  
**Typical runtime**: < 1 second

### Layer 2: Core Functionality Tests (Individual Components)

#### `test_device_interaction.py` - Device Interaction Test

**Purpose**: Tests basic device communication and discovery

- ✅ **DLL loading**: Validates DLL can be loaded successfully
- ✅ **Device discovery**: Tests finding connected spectrometers
- ✅ **Connection handling**: Tests device connection/disconnection (if hardware available)
- ✅ **Basic operations**: Simple device information retrieval
- ✅ **Graceful degradation**: Proper handling when no hardware is connected

**When to run**: To validate core device functionality
**Hardware required**: Optional (more comprehensive with hardware)
**Typical runtime**: < 1 second

#### `test_device_interaction_detailed.py` - Detailed Device Interaction Test

**Purpose**: Comprehensive device testing with diagnostics and error handling

- ✅ **DLL diagnostics**: Detailed DLL file analysis (size, date, properties)
- ✅ **Performance metrics**: Timing analysis for device operations
- ✅ **Error scenarios**: Invalid serials, timeout handling, error codes
- ✅ **Diagnostic output**: Detailed logging for troubleshooting
- ✅ **Device properties**: Complete device information extraction

**When to run**: For deep device troubleshooting or hardware validation
**Hardware required**: Optional (diagnostic info always available)
**Typical runtime**: 1-2 seconds

#### `test_verifiers.py` - Verifier Functions Test

**Purpose**: Tests all validation functions in the optosky_verifiers module

- ✅ **Serial number validation**: Valid/invalid format testing
- ✅ **Integration time validation**: Range checking with device limits
- ✅ **Spectrum data validation**: Array validation, type checking, range validation
- ✅ **Temperature validation**: Range checking, format validation
- ✅ **Wavelength validation**: Array validation, monotonic checking
- ✅ **GPIO/Trigger validation**: Hardware control parameter validation
- ✅ **Result validation**: Success/failure status validation

**When to run**: To validate parameter checking and error prevention
**Hardware required**: None
**Typical runtime**: < 1 second

### Layer 3: High-Level API Tests

_No tests yet._ The high-level API (`easy_spec.EasySpec`, `Spectrometer`, `Spectrum`, `Calibration`, `Advanced`) and the `easy-spec` CLI still need dedicated tests.

### Test Infrastructure

#### `run_all_tests.py` - Master Test Runner

**Purpose**: Comprehensive test execution with detailed reporting

- ✅ **Automated execution**: Runs all available test suites
- ✅ **Comprehensive reporting**: Detailed success/failure analysis
- ✅ **Performance analysis**: Timing and efficiency metrics
- ✅ **Categorized results**: Foundation, API, Device, Integration breakdowns
- ✅ **Hardware status**: Automatic hardware detection and reporting
- ✅ **Recommendations**: Actionable next steps based on results

**When to run**: For complete system validation
**Hardware required**: None (adapts to available hardware)
**Typical runtime**: 2-3 seconds

## Running Tests

### Quick Start

```bash
# Run all tests with comprehensive reporting
cd tests
python run_all_tests.py
```

### Individual Test Execution

```bash
# Foundation tests
python simple_test.py
python test_foundation.py

# Core functionality
python test_device_interaction.py
python test_device_interaction_detailed.py
python test_verifiers.py

```

### Using pytest (Alternative)

```bash
# Run specific test
pytest tests/unit/test_verifiers.py -v

# Run all tests with coverage
pytest tests/ -v --cov=easy_spec
```

## Interpreting Results

### Master Test Runner Output

The master test runner provides comprehensive analysis:

```
📊 COMPREHENSIVE TEST RESULTS
======================================================================

🔍 Individual Test Results:
✅ PASS - Simple Foundation Test              (  0.23s)
✅ PASS - Foundation & Core Test              (  0.15s)
...

📈 Summary Statistics:
   Total Test Suites: 8
   Passed: 8
   Failed: 0
   Success Rate: 100.0%

📂 Test Categories:
   Foundation Tests: 2/2 passed (100%)
   API & Validation Tests: 2/2 passed (100%)
   Device Tests: 2/2 passed (100%)
   Integration Tests: 1/1 passed (100%)

🎯 Overall Assessment:
   🎉 EXCELLENT: All test suites passed!
   ✨ System is fully validated and ready for production.
```

### Success Criteria

- **100% Foundation Tests**: System is properly set up
- **≥90% API Tests**: User interface is functional
- **≥80% Device Tests**: Hardware communication works (if hardware available)
- **≥90% Integration Tests**: Complete workflows are validated

### Hardware Status Indicators

- **"Device tests passed - hardware functionality available"**: Hardware connected and working
- **"Device tests failed - likely no hardware connected"**: Software-only validation
- **"Hardware: No devices connected"**: Expected when testing without hardware

## Test Development

### Adding New Tests

1. **Choose appropriate layer**: Foundation → Core → API → Integration
2. **Follow naming convention**: `test_[component].py`
3. **Include in master runner**: Add to `run_all_tests.py` test_suites list
4. **Handle hardware gracefully**: Test should work with/without hardware
5. **Provide clear output**: Use emoji indicators and descriptive messages

### Test Template

```python
#!/usr/bin/env python3
"""
[Test Name] for Optosky v2
[Description of what this test validates]
"""

import os
import sys

# Standard import setup for easy_spec tests
parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)

current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

def test_[component]():
    """Test [component] functionality."""
    print("🔧 Testing [component]...")

    try:
        # Test implementation
        print("✅ [Component] test passed")
        return True
    except Exception as e:
        print(f"❌ [Component] test failed: {e}")
        return False

def main():
    """Run all tests in this module."""
    print("🚀 [Test Suite Name]")
    print("="*50)

    tests = [
        (test_[component], "[Component] Test"),
    ]

    passed = 0
    for test_func, test_name in tests:
        if test_func():
            passed += 1

    print("="*50)
    print(f"📊 Results: {passed}/{len(tests)} tests passed")

    if passed == len(tests):
        print("🎉 All tests passed!")
        return True
    else:
        print("⚠️ Some tests failed")
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
```

### Mock vs Hardware Testing

**Mock Testing** (No Hardware Required):

- Object creation and initialization
- Parameter validation
- Error handling scenarios
- Data transformation
- API consistency

**Hardware Testing** (Physical Device Required):

- Actual device discovery
- Real spectrum acquisition
- Temperature control
- Hardware communication timing
- Device-specific error scenarios

### Best Practices

1. **Graceful degradation**: Always handle missing hardware gracefully
2. **Clear output**: Use emoji and descriptive messages
3. **Comprehensive coverage**: Test both success and failure paths
4. **Performance awareness**: Include timing for long operations
5. **Cleanup**: Properly clean up resources (files, connections)
6. **Documentation**: Clear docstrings explaining test purpose

## Troubleshooting

### Common Issues

#### Import Errors

```
❌ ImportError: No module named 'easy_spec'
```

**Solution**: Ensure you're running tests from the tests/ directory or the project root

#### DLL Loading Issues

```
❌ DLL loading failed: Could not find Driver.dll
```

**Solution**:

- Verify Driver.dll exists in project root
- Check DLL architecture (32-bit vs 64-bit)
- Ensure DLL dependencies are available

#### Hardware Connection Issues

```
ℹ️ No devices found (normal if no hardware connected)
```

**Solution**:

- Connect Optosky spectrometer via USB
- Install device drivers
- Check device manager for proper recognition
- Verify USB cable and connection

### Performance Issues

**Slow Test Execution**:

- Check for network timeouts in device discovery
- Verify DLL is not scanning for devices repeatedly
- Consider reducing test iteration counts for development

**Memory Issues**:

- Monitor object cleanup in integration tests
- Check for memory leaks in device connections
- Ensure proper cleanup in test teardown

### Hardware-Specific Issues

**Device Not Recognized**:

1. Check USB connection and cable
2. Verify device drivers installed
3. Test with Optosky's original software
4. Check device appears in device manager
5. Try different USB port

**Communication Timeouts**:

1. Increase timeout values in device discovery
2. Check for USB connection stability
3. Verify device is not used by other software
4. Test with device power cycle

**Inconsistent Results**:

1. Check for concurrent access to device
2. Verify device temperature stability
3. Ensure consistent integration times
4. Check for electromagnetic interference

### Getting Help

1. **Run diagnostic test**: `python test_device_interaction_detailed.py`
2. **Check master runner**: `python run_all_tests.py` for comprehensive analysis
3. **Review logs**: Individual test outputs provide detailed error information
4. **Hardware validation**: Test with Optosky's reference software first
5. **Community support**: Check documentation and community forums

## Current Coverage

Coverage has not been measured yet. Run `pytest tests/unit --cov=easy_spec` on a machine with the driver to get real figures.

What the suite covers today:

- **Foundation:** CFFI setup, DLL path resolution, `Core` instantiation and project structure (`tests/unit/simple_test.py`, `test_foundation.py`).
- **Core layer:** 1:1 mapping of driver functions and their signatures (`tests/unit/test_core_1to1_mapping.py`, `test_*_functions.py`, `test_dll_functions.py`).
- **Validation:** parameter verifiers and error types (`tests/unit/test_verifiers.py`).
- **Hardware:** device interaction tests in `tests/integration/device/` (require a connected spectrometer).

Not covered yet: the high-level API (`easy_spec.EasySpec`, `Spectrometer`, `Spectrum`, `Calibration`, `Advanced`) and the `easy-spec` CLI.
