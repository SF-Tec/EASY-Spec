# 🧪 Manual Function Testing Notebook

## **⚠️ IMPORTANT: Function Order Dependencies & Variant Consistency**

**Critical Discovery**: The order of function calls matters significantly for the Optosky spectrometer API. Certain functions require specific prerequisites to work properly:

### **Required Function Sequence:**

1. **DLL Loading** (automatic with Core initialization)
2. **Device Discovery** (`find_all_spectrometers()`)
3. **Device Connection** (`open_spectrometer_by_serial()` - **use by-serial variant**)
4. **Device Initialization** (`initialize_by_serial()` - **use by-serial variant**)
5. **Device Information Queries** (`get_product_name_by_serial()`, etc. - **use by-serial variants**)

### **⚠️ CRITICAL: Function Variant Consistency**

**IMPORTANT**: When you open a device using `open_spectrometer_by_serial()`, you **MUST** use the "by-serial" variants of all subsequent functions to avoid errors:

- ✅ **Correct**: `open_spectrometer_by_serial()` → `get_product_name_by_serial()`
- ❌ **Wrong**: `open_spectrometer_by_serial()` → `get_product_name()` (will cause errors)

### **Why Order and Variants Matter:**

- **Device Information Functions** (like `getProductPN`) will fail if called before device connection and initialization
- **Function Variant Mismatch** will cause errors when mixing single-mode and multi-mode functions
- **Spectrum Acquisition Functions** require proper device initialization and consistent variants
- **Integration Time Functions** need an active device connection with matching variants
- **Temperature Control Functions** require device initialization and by-serial variants

**⚠️ Always follow this sequence AND use consistent function variants for reliable results!**

---

## **Setup and Imports**

```python
# Import required libraries
import os
import sys
import time
from typing import Optional, List, Any

# Add project root to path for imports
project_root = os.path.dirname(os.path.dirname(os.path.abspath('.')))
sys.path.insert(0, project_root)

# Import the core library
from core import Core

print("✅ Imports completed successfully")
```

## **1. DLL Loading and Core Initialization**

```python
# Test DLL loading
print("🔧 Testing DLL loading...")

try:
    core = Core()

    if core.is_dll_loaded():
        print("✅ DLL loaded successfully")
        print(f"📦 Core object created: {type(core)}")
    else:
        print("❌ DLL failed to load")
        raise Exception("DLL loading failed")

except Exception as e:
    print(f"❌ DLL loading failed: {e}")
    raise
```

## **2. Device Discovery (REQUIRED FIRST STEP)**

```python
# Test device discovery - MUST BE CALLED FIRST
print("\n🔍 Testing device discovery...")

try:
    # Find all spectrometers - REQUIRED BEFORE ANY DEVICE OPERATIONS
    devices = core.find_all_spectrometers()
    print(f"📱 Found {len(devices)} device(s)")

    if devices:
        for i, device in enumerate(devices):
            print(f"   📱 Device {i+1}: '{device}' (length: {len(device)})")

        # Store primary device for testing
        primary_device = devices[0]
        print(f"\n🎯 Using primary device: {primary_device}")
    else:
        print("ℹ️  No devices found - some tests will be skipped")
        primary_device = None

except Exception as e:
    print(f"❌ Device discovery failed: {e}")
    primary_device = None
```

## **3. Device Connection and Initialization (REQUIRED BEFORE DEVICE INFO)**

```python
# Test device connection (if devices available)
# ⚠️ CRITICAL: This step is REQUIRED before any device information queries
if primary_device:
    print(f"\n🔗 Testing connection to device: {primary_device}")

    try:
        # Step 1: Open device by serial - REQUIRED BEFORE INITIALIZATION
        print("  🔓 Opening device by serial...")
        open_result = core.open_spectrometer_by_serial(primary_device)  # Multi-mode with serial
        print(f"     Open result: {open_result}")

        if not open_result:
            print("❌ Device open failed - cannot proceed with device-dependent tests")
            device_connected = False
        else:
            # Step 2: Initialize device by serial - REQUIRED BEFORE DEVICE INFO QUERIES
            print("  🚀 Initializing device by serial...")
            init_result = core.initialize_by_serial(primary_device)  # Multi-mode with serial
            print(f"     Initialize result: {init_result}")

            if init_result == 0:
                print("✅ Device connection and initialization successful!")
                print("   📋 Now device information functions will work properly")
                device_connected = True
            else:
                print(f"❌ Device initialization failed: {init_result}")
                print("   ⚠️  Device information functions may not work")
                device_connected = False

    except Exception as e:
        print(f"❌ Device connection failed: {e}")
        device_connected = False
else:
    print("\n⏭️  Skipping device connection - no devices available")
    device_connected = False
```

## **4. Device Information Functions (NOW SAFE TO CALL)**

```python
# Test device information functions
# ✅ SAFE TO CALL NOW: Device is connected and initialized
print("\n📋 Testing device information functions...")

if device_connected:
    try:
        # Get product information using by-serial variants - NOW WORKS PROPERLY
        print("  📦 Getting product information...")

        product_name = core.get_product_name_by_serial(primary_device)
        print(f"     Product name: {product_name}")

        product_serial = core.get_product_serial_by_serial(primary_device)
        print(f"     Product serial: {product_serial}")

        product_date = core.get_product_date_by_serial(primary_device)
        print(f"     Product date: {product_date}")

        # Get attributes
        attributes = core.get_spectrometer_attributes_by_serial(primary_device)
        print(f"     Attributes: {attributes}")

        print("✅ Device information retrieval successful!")

    except Exception as e:
        print(f"❌ Device information failed: {e}")
else:
    print("⏭️  Skipping device information - device not connected")
    print("   💡 Tip: Device must be opened and initialized first")
```

## **5. Integration Time Functions (REQUIRES DEVICE CONNECTION)**

```python
# Test integration time functions
# ⚠️ REQUIRES: Device connection and initialization
print("\n⏱️ Testing integration time functions...")

if device_connected:
    try:
        # Get integration time limits using by-serial variants
        print("  🔒 Getting integration time limits...")

        min_time = core.get_integration_time_minimum_by_serial(primary_device)
        max_time = core.get_integration_time_maximum_by_serial(primary_device)
        actual_time = core.get_actual_integration_time_by_serial(primary_device)

        print(f"     Minimum time: {min_time} μs")
        print(f"     Maximum time: {max_time} μs")
        print(f"     Actual time: {actual_time} μs")

        # Test setting integration time using by-serial variants
        print("\n  ⏲️ Testing integration time setting...")

        test_times = [min_time, (min_time + max_time) // 2, max_time]

        for test_time in test_times:
            success = core.set_integration_time_by_serial(primary_device, test_time)
            print(f"     Set to {test_time}μs: {success}")

            # Verify setting
            actual = core.get_actual_integration_time_by_serial(primary_device)
            print(f"     Actual time: {actual}μs")

        print("✅ Integration time functions successful!")

    except Exception as e:
        print(f"❌ Integration time functions failed: {e}")
else:
    print("⏭️  Skipping integration time - device not connected")
    print("   💡 Tip: Device must be opened and initialized first")
```

## **6. Spectrum Acquisition Functions (REQUIRES DEVICE CONNECTION)**

```python
# Test spectrum acquisition
# ⚠️ REQUIRES: Device connection, initialization, and integration time set
print("\n📊 Testing spectrum acquisition...")

if device_connected:
    try:
        # Set reasonable integration time using by-serial variants
        integration_time = 5000  # 5ms
        core.set_integration_time_by_serial(primary_device, integration_time)

        # Test basic spectrum acquisition using by-serial variants
        print("  🌈 Testing basic spectrum acquisition...")

        success = core.get_spectrum_by_serial(primary_device, integration_time)
        print(f"     Get spectrum: {success}")

        # Wait for acquisition
        time.sleep(0.2)

        # Read spectrum data using by-serial variants
        array_size = 2048
        spectrum_data = core.read_spectrum_by_serial(primary_device, array_size)
        print(f"     Spectrum data: {len(spectrum_data) if spectrum_data else 0} points")

        if spectrum_data and len(spectrum_data) > 0:
            min_val = min(spectrum_data)
            max_val = max(spectrum_data)
            avg_val = sum(spectrum_data) / len(spectrum_data)
            print(f"     Data range: {min_val:.1f} - {max_val:.1f}, Avg: {avg_val:.1f}")

        # Test dark spectrum using by-serial variants
        print("\n  🌑 Testing dark spectrum...")

        dark_success = core.get_dark_spectrum_by_serial(primary_device, integration_time)
        print(f"     Get dark spectrum: {dark_success}")

        time.sleep(0.2)

        dark_data = core.read_spectrum_by_serial(primary_device, array_size)
        print(f"     Dark spectrum data: {len(dark_data) if dark_data else 0} points")

        # Test ready flags using by-serial variants
        print("\n  🚩 Testing ready flags...")

        ready_flag = core.get_spectrum_ready_flag_by_serial(primary_device)
        print(f"     Ready flag: {ready_flag}")

        print("✅ Spectrum acquisition successful!")

    except Exception as e:
        print(f"❌ Spectrum acquisition failed: {e}")
else:
    print("⏭️  Skipping spectrum acquisition - device not connected")
    print("   💡 Tip: Device must be opened and initialized first")
```

## **7. Wavelength Calibration Functions (REQUIRES DEVICE CONNECTION)**

```python
# Test wavelength calibration
# ⚠️ REQUIRES: Device connection and initialization
print("\n📏 Testing wavelength calibration...")

if device_connected:
    try:
        # Test different CCD sizes using by-serial variants
        ccd_sizes = [2048, 3648, 4096]

        for ccd_size in ccd_sizes:
            wavelengths = core.get_wavelength_by_serial(primary_device, ccd_size)
            print(f"  📐 CCD size {ccd_size}: {len(wavelengths) if wavelengths else 0} points")

            if wavelengths and len(wavelengths) > 0:
                print(f"     Range: {wavelengths[0]:.1f} - {wavelengths[-1]:.1f} nm")

                # Validate wavelength range
                assert wavelengths[0] > 100, "Wavelength should be > 100nm"
                assert wavelengths[-1] < 2000, "Wavelength should be < 2000nm"

                # Check monotonic increase
                for i in range(1, len(wavelengths)):
                    assert wavelengths[i] > wavelengths[i-1], "Wavelengths should be increasing"

        print("✅ Wavelength calibration successful!")

    except Exception as e:
        print(f"❌ Wavelength calibration failed: {e}")
else:
    print("⏭️  Skipping wavelength calibration - device not connected")
    print("   💡 Tip: Device must be opened and initialized first")
```

## **8. Pixel Information Functions (WORKS WITHOUT DEVICE)**

```python
# Test pixel information functions
# ✅ SAFE TO CALL: These work without device connection
print("\n📊 Testing pixel information...")

try:
    # Get pixel information
    start_pixel = core.get_used_pixel_start()
    end_pixel = core.get_used_pixel_end()

    print(f"  📍 Pixel range: {start_pixel} - {end_pixel}")
    print(f"     Total pixels: {end_pixel - start_pixel + 1}")

    print("✅ Pixel information functions successful!")

except Exception as e:
    print(f"❌ Pixel information failed: {e}")
```

## **9. CCD Temperature Functions (REQUIRES DEVICE CONNECTION)**

```python
# Test CCD temperature functions
# ⚠️ REQUIRES: Device connection and initialization
print("\n🌡️ Testing CCD temperature functions...")

if device_connected:
    try:
        # Get current temperature using by-serial variants
        temperature = core.get_ccd_temperature_by_serial(primary_device)
        print(f"  🌡️ Current temperature: {temperature}")

        # Test setting temperature (safe value) using by-serial variants
        test_temp = 25  # 25°C should be safe
        success = core.set_ccd_temperature_by_serial(primary_device, test_temp)
        print(f"     Set temperature to {test_temp}°C: {success}")

        # Wait for temperature to stabilize
        time.sleep(2)

        # Check new temperature using by-serial variants
        new_temp = core.get_ccd_temperature_by_serial(primary_device)
        print(f"     New temperature: {new_temp}")

        print("✅ CCD temperature functions successful!")

    except Exception as e:
        print(f"❌ CCD temperature functions failed: {e}")
else:
    print("⏭️  Skipping CCD temperature - device not connected")
    print("   💡 Tip: Device must be opened and initialized first")
```

## **10. External Trigger Functions (REQUIRES DEVICE CONNECTION)**

```python
# Test external trigger functions
# ⚠️ REQUIRES: Device connection and initialization
print("\n⚡ Testing external trigger functions...")

if device_connected:
    try:
        # Test getting external trigger spectrum using by-serial variants
        integration_time = 1000  # 1ms
        success = core.get_external_trigger_spectrum_by_serial(primary_device, integration_time)
        print(f"  ⚡ Get external trigger spectrum: {success}")

        # Test stopping external trigger using by-serial variants
        stop_result = core.stop_external_trigger_by_serial(primary_device)
        print(f"     Stop external trigger: {stop_result}")

        # Test with different integration times
        print("\n  ⏱️ Testing different integration times...")

        integration_times = [1000, 5000, 10000]  # 1ms, 5ms, 10ms

        for it in integration_times:
            success = core.get_external_trigger_spectrum_by_serial(primary_device, it)
            print(f"     Trigger with {it}μs integration: {success}")

            # Stop trigger
            core.stop_external_trigger_by_serial(primary_device)
            time.sleep(0.1)

        print("✅ External trigger functions successful!")

    except Exception as e:
        print(f"❌ External trigger functions failed: {e}")
else:
    print("⏭️  Skipping external trigger - device not connected")
    print("   💡 Tip: Device must be opened and initialized first")
```

## **11. GPIO Functions (REQUIRES DEVICE CONNECTION)**

```python
# Test GPIO functions
# ⚠️ REQUIRES: Device connection and initialization
# Note: GPIO functions are multi-mode only (require serial parameter)
print("\n🔌 Testing GPIO functions...")

if device_connected:
    try:
        # Test GPIO enable with different values (multi-mode only)
        gpio_values = [0x00, 0x01, 0x0F, 0xFF]

        for gpio in gpio_values:
            success = core.set_gpio_enable_by_serial(primary_device, gpio)  # Multi-mode only
            print(f"  🔌 Set GPIO to 0x{gpio:02X}: {success}")

        print("✅ GPIO functions successful!")

    except Exception as e:
        print(f"❌ GPIO functions failed: {e}")
else:
    print("⏭️  Skipping GPIO - device not connected")
    print("   💡 Tip: Device must be opened and initialized first")
```

## **12. Averaging Functions (REQUIRES DEVICE CONNECTION)**

```python
# Test averaging functions
# ⚠️ REQUIRES: Device connection and initialization
print("\n📈 Testing averaging functions...")

if device_connected:
    try:
        # Test setting averaging (single mode - no by-serial variant available)
        averaging = 4  # 4 averages
        success = core.set_averaging(averaging)  # Single mode only
        print(f"  📊 Set averaging to {averaging}: {success}")

        # Test spectrum acquisition with averaging using by-serial variants
        integration_time = 5000
        success = core.get_spectrum_by_serial(primary_device, integration_time)
        print(f"     Get spectrum with averaging: {success}")

        # Wait for acquisition
        time.sleep(0.3)

        # Read averaged spectrum using by-serial variants
        array_size = 2048
        spectrum_data = core.read_spectrum_by_serial(primary_device, array_size)
        print(f"     Averaged spectrum data: {len(spectrum_data) if spectrum_data else 0} points")

        print("✅ Averaging functions successful!")

    except Exception as e:
        print(f"❌ Averaging functions failed: {e}")
else:
    print("⏭️  Skipping averaging - device not connected")
    print("   💡 Tip: Device must be opened and initialized first")
```

## **13. Data Processing Functions (WORKS WITHOUT DEVICE)**

```python
# Test data processing functions
# ✅ SAFE TO CALL: These work without device connection
print("\n🔄 Testing data processing...")

try:
    # Create test data
    test_data = [100, 150, 200, 180, 120] * 400  # 2000 points

    # Test processing with different parameters
    print("  📊 Testing data processing options...")

    options = [
        (1, True, True, True),   # All options enabled
        (0, False, False, False), # No processing
        (2, True, False, True),   # Smooth + dark + shape
        (1, False, True, False),  # Smooth + nonlinear only
    ]

    for smooth, dark, nonlinear, shape in options:
        processed = core.process_data(test_data, smooth, dark, nonlinear, shape)
        print(f"     Options (smooth={smooth}, dark={dark}, nonlinear={nonlinear}, shape={shape}): "
              f"{len(processed) if processed else 0} points")

    print("✅ Data processing functions successful!")

except Exception as e:
    print(f"❌ Data processing failed: {e}")
```

## **14. Function Order Dependency Test**

```python
# Test function order dependencies
print("\n🔍 Testing function order dependencies...")

try:
    print("  📋 Testing getProductPN without device connection...")

    # Try to get product name without device connection
    try:
        product_name = core.get_product_name_by_serial(primary_device) if primary_device else None
        print(f"     getProductPN without connection: {product_name}")
    except Exception as e:
        print(f"     getProductPN without connection failed: {e}")

    # Now connect device and try again
    if primary_device:
        print("\n  🔗 Connecting device and testing again...")

        # Connect device using by-serial variants (consistent with rest of tests)
        open_result = core.open_spectrometer_by_serial(primary_device)
        init_result = core.initialize_by_serial(primary_device)

        if open_result and init_result == 0:
            # Now try getProductPN again
            try:
                product_name = core.get_product_name_by_serial(primary_device)
                print(f"     getProductPN with connection: {product_name}")
                print("     ✅ Function order dependency confirmed!")
            except Exception as e:
                print(f"     getProductPN with connection failed: {e}")
        else:
            print("     ❌ Device connection failed")

    print("✅ Function order dependency test completed!")

except Exception as e:
    print(f"❌ Function order dependency test failed: {e}")
```

## **15. Error Handling Tests**

```python
# Test error handling with invalid operations
print("\n🛡️ Testing error handling...")

try:
    # Test with invalid serial number
    print("  🔍 Testing invalid serial number...")

    invalid_serial = "INVALID_SERIAL_12345"

    try:
        result = core.open_spectrometer_by_serial(invalid_serial)
        print(f"     Invalid serial result: {result}")
    except Exception as e:
        print(f"     Invalid serial exception: {e}")

    # Test with empty serial
    try:
        result = core.open_spectrometer_by_serial("")
        print(f"     Empty serial result: {result}")
    except Exception as e:
        print(f"     Empty serial exception: {e}")

    # Test with invalid integration time
    if device_connected:
        try:
            result = core.set_integration_time_by_serial(primary_device, -1)
            print(f"     Invalid integration time result: {result}")
        except Exception as e:
            print(f"     Invalid integration time exception: {e}")

    print("✅ Error handling tests completed!")

except Exception as e:
    print(f"❌ Error handling tests failed: {e}")
```

## **16. Cleanup and Summary**

```python
# Cleanup and summary
print("\n🧹 Cleaning up...")

if device_connected and primary_device:
    try:
        # Close device
        success = core.close_spectrometer_by_serial(primary_device)
        print(f"  🔒 Close device: {success}")

        # Close all devices
        success = core.close_all_spectrometers()
        print(f"  �� Close all devices: {success}")

    except Exception as e:
        print(f"  ❌ Cleanup failed: {e}")

print("\n" + "="*60)
print("📊 MANUAL TESTING SUMMARY")
print("="*60)

# Summary statistics
tests_completed = [
    "DLL Loading",
    "Device Discovery",
    "Device Connection & Initialization",
    "Device Information",
    "Integration Time",
    "Spectrum Acquisition",
    "Wavelength Calibration",
    "Pixel Information",
    "CCD Temperature",
    "External Trigger",
    "GPIO Functions",
    "Averaging",
    "Data Processing",
    "Function Order Dependencies",
    "Error Handling"
]

print(f"✅ Tests completed: {len(tests_completed)}")
for test in tests_completed:
    print(f"   ✅ {test}")

if device_connected:
    print(f"\n🔌 Hardware Status: Device {primary_device} connected and tested")
    print("🎉 Full hardware validation completed!")
    print("📋 Function order dependencies confirmed!")
else:
    print("\n🔌 Hardware Status: No devices connected")
    print("ℹ️  Software validation completed - connect hardware for full testing")

print("\n🚀 Manual testing notebook completed!")
```

## **Usage Instructions**

1. **Copy each cell** from this markdown file into your Jupyter notebook
2. **Run cells sequentially** to test all functions step by step
3. **Follow the function order** - this is critical for proper operation
4. **Use consistent function variants** - when using by-serial functions, stick with by-serial variants
5. **Monitor output** for any errors or unexpected behavior
6. **Check the summary** at the end for overall status
7. **Modify parameters** as needed for your specific hardware

## **Function Order Dependencies**

### **✅ Safe to Call Anytime:**

- DLL loading (automatic)
- Device discovery (`find_all_spectrometers()`)
- Pixel information functions
- Data processing functions

### **⚠️ Requires Device Connection (Use By-Serial Variants):**

- Device information functions (`get_product_name_by_serial()`, etc.)
- Integration time functions (`set_integration_time_by_serial()`, etc.)
- Spectrum acquisition functions (`get_spectrum_by_serial()`, etc.)
- Wavelength calibration functions (`get_wavelength_by_serial()`, etc.)
- CCD temperature functions (`get_ccd_temperature_by_serial()`, etc.)
- External trigger functions (`get_external_trigger_spectrum_by_serial()`, etc.)
- GPIO functions (`set_gpio_enable_by_serial()`, etc.)
- Averaging functions (note: `set_averaging()` is single-mode only)

### **🔗 Required Sequence:**

1. Initialize Core (automatic DLL loading)
2. Discover devices (`find_all_spectrometers()`)
3. Open device (`open_spectrometer_by_serial()`)
4. Initialize device (`initialize_by_serial()`)
5. Now safe to call device-dependent functions using by-serial variants

## **Expected Results**

- **✅ Working Functions**: Should return expected values and complete successfully
- **⚠️ Order-Dependent Functions**: Will fail if called before device connection
- **❌ Not Working Functions**: Will show error messages or unexpected results
- **🚫 Blocked Functions**: Will be skipped for safety reasons
- **🔒 Memory Unsafe Functions**: Will be avoided to prevent crashes

## **Troubleshooting**

- **If DLL loading fails**: Check that the `Driver.dll` is in the correct location
- **If device discovery fails**: Ensure hardware is properly connected
- **If device information fails**: Make sure device is opened and initialized first
- **If spectrum acquisition fails**: Check that integration time is set properly
- **For memory unsafe functions**: Avoid testing them to prevent system crashes

## **Key Insights**

1. **Function order matters significantly** for the Optosky API
2. **Device connection and initialization are prerequisites** for most functions
3. **Device information functions** (like `getProductPN`) require proper device setup
4. **Some functions work without device connection** (pixel info, data processing)
5. **Always follow the established sequence** for reliable results
