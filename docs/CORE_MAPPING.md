# Core Module 1:1 Mapping Documentation

This document provides a comprehensive mapping between the C API functions in `Driver_app.h` and their Python wrappers in the core module.

## Overview

The core module provides a thin, direct wrapper over the Optosky Driver.dll C API. Each C function has a corresponding Python method that maintains the same semantics while providing Pythonic interfaces.

## Constants Mapping

All C macros and defines are exposed as Python constants:

| C Macro/Define            | Python Constant           | Value | Description               |
| ------------------------- | ------------------------- | ----- | ------------------------- |
| `INIT_SUCCESS`            | `INIT_SUCCESS`            | 0     | Initialization successful |
| `THREAD_ERRORFLAG`        | `THREAD_ERRORFLAG`        | 0x01  | Thread error flag         |
| `GAIT_ERRORFLAG`          | `GAIT_ERRORFLAG`          | 0x02  | Gait error flag           |
| `RSCFS_ERRORFLAG`         | `RSCFS_ERRORFLAG`         | 0x04  | RSCFS error flag          |
| `RLCFS_ERRORFLAG`         | `RLCFS_ERRORFLAG`         | 0x08  | RLCFS error flag          |
| `RWCFS_ERRORFLAG`         | `RWCFS_ERRORFLAG`         | 0x10  | RWCFS error flag          |
| `RDCFS_ERRORFLAG`         | `RDCFS_ERRORFLAG`         | 0x20  | RDCFS error flag          |
| `SPECTRUMDATA_READY`      | `SPECTRUMDATA_READY`      | 1     | Spectrum data ready       |
| `SPECTRUMDATA_VALID`      | `SPECTRUMDATA_VALID`      | 1     | Spectrum data valid       |
| `SPECTRUMDATA_INVALID`    | `SPECTRUMDATA_INVALID`    | 0     | Spectrum data invalid     |
| `ON_SPECTRUM_MSG_BASE`    | `ON_SPECTRUM_MSG_BASE`    | 0x700 | Message base              |
| `ON_SPECTRUM_RECEIVEDATA` | `ON_SPECTRUM_RECEIVEDATA` | 0x700 | Message received          |

## Function Mapping

### Spectrometer Management Functions

| C Function                    | Python Method                             | Domain       | Description                      |
| ----------------------------- | ----------------------------------------- | ------------ | -------------------------------- |
| `openSpectraMeter()`          | `open_spectrometer()`                     | Spectrometer | Open single spectrometer         |
| `closeSpectraMeter()`         | `close_spectrometer()`                    | Spectrometer | Close single spectrometer        |
| `initialize()`                | `initialize()`                            | Spectrometer | Initialize single spectrometer   |
| `findSpectraMeters()`         | `find_all_spectrometers()`                | Spectrometer | Find all spectrometers           |
| `switchSpectraMeters()`       | `switch_to_spectrometer()`                | Spectrometer | Switch active spectrometer       |
| `findSpectraMeterBySerial()`  | `find_spectrometer_by_serial()`           | Spectrometer | Find specific spectrometer       |
| `closeAllSpectroMeter()`      | `close_all_spectrometers()`               | Spectrometer | Close all spectrometers          |
| `closeSpectroMeterBySerial()` | `close_spectrometer_by_serial()`          | Spectrometer | Close specific spectrometer      |
| `openAllSpectroMeter()`       | `open_all_spectrometers()`                | Spectrometer | Open all spectrometers           |
| `openSpectroMeterBySerial()`  | `open_spectrometer_by_serial()`           | Spectrometer | Open specific spectrometer       |
| `initializeBySerial()`        | `initialize_by_serial()`                  | Spectrometer | Initialize specific spectrometer |
| `initializeAll()`             | `initialize_all()`                        | Spectrometer | Initialize all spectrometers     |
| `getProductDate()`            | `get_product_date()`                      | Spectrometer | Get product date                 |
| `getProductPN()`              | `get_product_name()`                      | Spectrometer | Get product name                 |
| `getProductSN()`              | `get_product_serial()`                    | Spectrometer | Get product serial               |
| `getProductPNBySerial()`      | `get_product_name_by_serial()`            | Spectrometer | Get product name by serial       |
| `getAttribute()`              | `get_spectrometer_attributes()`           | Spectrometer | Get spectrometer attributes      |
| `getAttributeBySerial()`      | `get_spectrometer_attributes_by_serial()` | Spectrometer | Get attributes by serial         |

### Spectrum Acquisition Functions

| C Function                             | Python Method                              | Domain   | Description                        |
| -------------------------------------- | ------------------------------------------ | -------- | ---------------------------------- |
| `getSpectrum()`                        | `get_spectrum()`                           | Spectrum | Start spectrum acquisition         |
| `getDarkSpectrum()`                    | `get_dark_spectrum()`                      | Spectrum | Start dark spectrum acquisition    |
| `ReadSpectrum()`                       | `read_spectrum()`                          | Spectrum | Read spectrum data                 |
| `getSpectrumDataReadyFlag()`           | `get_spectrum_ready_flag()`                | Spectrum | Check spectrum ready flag          |
| `setAverage()`                         | `set_averaging()`                          | Spectrum | Set averaging count                |
| `getSpectrumBySerial()`                | `get_spectrum_by_serial()`                 | Spectrum | Start spectrum by serial           |
| `readSpectrumBySerial()`               | `read_spectrum_by_serial()`                | Spectrum | Read spectrum by serial            |
| `getSpectrumDataReadyFlagBySerial()`   | `get_spectrum_ready_flag_by_serial()`      | Spectrum | Check ready flag by serial         |
| `clearSpectrumDataReadyFlagBySerial()` | `clear_spectrum_ready_flag_by_serial()`    | Spectrum | Clear ready flag by serial         |
| `getDarkSpectrumBySerial()`            | `get_dark_spectrum_by_serial()`            | Spectrum | Start dark spectrum by serial      |
| `setIntegrationTime()`                 | `set_integration_time()`                   | Spectrum | Set integration time               |
| `getActualIntegrationTime()`           | `get_actual_integration_time()`            | Spectrum | Get current integration time       |
| `getIntegrationTimeMaximum()`          | `get_integration_time_maximum()`           | Spectrum | Get maximum integration time       |
| `getIntegrationTimeMinimum()`          | `get_integration_time_minimum()`           | Spectrum | Get minimum integration time       |
| `setIntegrationTimeBySerial()`         | `set_integration_time_by_serial()`         | Spectrum | Set integration time by serial     |
| `getActualIntegrationTimeBySerial()`   | `get_actual_integration_time_by_serial()`  | Spectrum | Get integration time by serial     |
| `getIntegrationTimeMaximumBySerial()`  | `get_integration_time_maximum_by_serial()` | Spectrum | Get max integration time by serial |
| `getIntegrationTimeMinimumBySerial()`  | `get_integration_time_minimum_by_serial()` | Spectrum | Get min integration time by serial |

### Calibration Functions

| C Function                | Python Method                 | Domain      | Description                |
| ------------------------- | ----------------------------- | ----------- | -------------------------- |
| `getWavelength()`         | `get_wavelength()`            | Calibration | Get wavelength calibration |
| `getWavelengthBySerial()` | `get_wavelength_by_serial()`  | Calibration | Get wavelength by serial   |
| `getUsedPixelStart()`     | `get_used_pixel_start()`      | Calibration | Get used pixel start       |
| `getUsedPixelEnd()`       | `get_used_pixel_end()`        | Calibration | Get used pixel end         |
| `dataProcess()`           | `process_data()`              | Calibration | Process spectrum data      |
| `getPixelCountBySerial()` | `get_pixel_count_by_serial()` | Calibration | Get pixel count by serial  |

### Advanced Functions

| C Function                     | Python Method                               | Domain   | Description                      |
| ------------------------------ | ------------------------------------------- | -------- | -------------------------------- |
| `getCCDTecTemperature()`       | `get_ccd_temperature()`                     | Advanced | Get CCD temperature              |
| `setCCDTecTemperature()`       | `set_ccd_temperature()`                     | Advanced | Set CCD temperature              |
| `getCCDTecTEMPBySerial()`      | `get_ccd_temperature_by_serial()`           | Advanced | Get CCD temperature by serial    |
| `setCCDTecTEMPBySerial()`      | `set_ccd_temperature_by_serial()`           | Advanced | Set CCD temperature by serial    |
| `getExtTrigSpectrum()`         | `get_external_trigger_spectrum()`           | Advanced | Start external trigger           |
| `stopexttrig()`                | `stop_external_trigger()`                   | Advanced | Stop external trigger            |
| `getExtTrigSpectrumBySerial()` | `get_external_trigger_spectrum_by_serial()` | Advanced | Start external trigger by serial |
| `stopExtTrigBySerial()`        | `stop_external_trigger_by_serial()`         | Advanced | Stop external trigger by serial  |
| `setGPIOEnableBySerial()`      | `set_gpio_enable_by_serial()`               | Advanced | Set GPIO enable by serial        |

## Type Conversions

### C to Python Type Mappings

| C Type        | Python Type   | Notes                                |
| ------------- | ------------- | ------------------------------------ |
| `bool`        | `bool`        | Direct mapping                       |
| `int`         | `int`         | Direct mapping                       |
| `float*`      | `list[float]` | Array converted to list              |
| `int*`        | `list[int]`   | Array converted to list              |
| `const char*` | `str`         | String converted to Python str       |
| `u8[]`        | `str`         | Buffer converted to string           |
| `ErrorFlag`   | `int`         | Error code returned as int           |
| `Spectrumsp`  | `list[int]`   | Spectrum structure converted to list |

### Python to C Type Conversions

| Python Type | C Type   | Conversion Method                 |
| ----------- | -------- | --------------------------------- |
| `str`       | `char[]` | `ffi.new("char[]", str.encode())` |
| `list[int]` | `int[]`  | `ffi.new("int[]", list)`          |
| `int`       | `int`    | Direct pass-through               |
| `bool`      | `bool`   | Direct pass-through               |

## Error Handling

### Error Code Interpretation

The core module provides helper functions for interpreting error codes:

- `get_error_name(error_code)` - Get descriptive name for error code
- `is_init_success(error_code)` - Check if initialization was successful
- `get_spectrum_status_name(status_code)` - Get descriptive name for spectrum status
- `is_spectrum_valid(status_code)` - Check if spectrum data is valid
- `is_spectrum_ready(status_code)` - Check if spectrum data is ready

### Return Value Patterns

| Function Type     | Success Return | Error Return | Notes                          |
| ----------------- | -------------- | ------------ | ------------------------------ |
| Boolean functions | `True`         | `False`      | Direct C bool mapping          |
| Data functions    | `list/str`     | `None`       | Null pointer converted to None |
| Error functions   | `int`          | `int`        | Error code returned as-is      |
| Void functions    | `None`         | `None`       | No return value                |

## Buffer Size Constants

| Constant                   | Value | Usage                       |
| -------------------------- | ----- | --------------------------- |
| `MAX_SPECTRUM_SIZE`        | 4096  | Maximum spectrum array size |
| `PRODUCT_INFO_BUFFER_SIZE` | 64    | Product info string buffer  |
| `SERIAL_BUFFER_SIZE`       | 32    | Serial number buffer        |

## Usage Examples

### Basic Usage

```python
from easy_spec.core import Core, INIT_SUCCESS

# Initialize core
core = Core()

# Find and open spectrometer
serials = core.find_all_spectrometers()
if serials:
    core.open_spectrometer_by_serial(serials[0])
    result = core.initialize_by_serial(serials[0])

    if result == INIT_SUCCESS:
        # Get wavelength calibration
        wavelengths = core.get_wavelength_by_serial(serials[0], 2048)

        # Acquire spectrum
        core.get_spectrum_by_serial(serials[0], 100000)  # 100ms integration
        spectrum = core.read_spectrum_by_serial(serials[0], 2048)
```

### Error Handling

```python
from easy_spec.core import Core, INIT_SUCCESS, get_error_name

core = Core()
result = core.initialize()

if result == INIT_SUCCESS:
    print("Initialization successful")
else:
    print(f"Initialization failed: {get_error_name(result)}")
```

## Notes

1. **Safety Parameters**: Some C functions that return arrays (like `getWavelength()`) require a size parameter in Python to prevent buffer overruns.

2. **Null Pointer Handling**: C functions that return pointers are checked for NULL and converted to `None` in Python.

3. **String Encoding**: Python strings are automatically encoded to UTF-8 when passed to C functions.

4. **Memory Management**: CFFI handles memory management automatically for temporary buffers.

5. **Missing Functions**: Some functions declared in `Driver_app.h` are not exported from `Driver.dll`:

   - `getPixelCount()` - Not implemented in DLL
   - `getUsedPixelStartBySerial()` - Not in header
   - `getUsedPixelEndBySerial()` - Not in header

6. **Non-Functional Functions**: Some functions may not work on all spectrometer models:
   - `setAverageBySerial()` - May not be functional on some models

## Verification

The mapping can be verified using the test suite:

```bash
python -m pytest tests/unit/test_core_1to1_mapping.py -v
```

This test suite ensures that:

- All C functions are properly wrapped
- Constants are correctly exposed
- Error handling is consistent
- Documentation is complete
