# 🚀 Optosky Function Status Summary

## **Quick Reference Guide**

**Status Legend:**

- ✅ **WORKING** - Function tested and operational
- ⚠️ **NOT TESTED** - Hardware limitations or missing equipment
- ❌ **NOT WORKING** - Function fails or returns errors
- 🚫 **USER BLOCKED** - Blocked for safety (can damage hardware)
- 🔒 **MEMORY UNSAFE** - Causes access violations

---

## **📱 Device Control Functions (18)**

| Function                         | Status | Notes                                  |
| -------------------------------- | ------ | -------------------------------------- |
| `findSpectraMeter`               | ❌     | Returns -1771663615                    |
| `openSpectraMeter`               | ✅     | Opens default spectrometer             |
| `closeSpectraMeter`              | ✅     | Closes default spectrometer            |
| `initialize`                     | ✅     | Initializes default spectrometer       |
| `startScan`                      | ✅     | Starts continuous scanning             |
| `stopexttrig`                    | ✅     | Stops external trigger                 |
| `findSpectraMeterBySerial`       | ✅     | Finds by serial number                 |
| `openSpectroMeterBySerial`       | ✅     | Opens by serial number                 |
| `closeSpectroMeterBySerial`      | ✅     | Closes by serial number                |
| `initializeBySerial`             | ✅     | Initializes by serial number           |
| `stopExtTrigBySerial`            | ✅     | Stops external trigger by serial       |
| `findSpectraMeters`              | ✅     | Enhanced multi-device finder           |
| `switchSpectraMeters`            | ⚠️     | Not tested - function not operational  |
| `setCurrentMeter`                | ⚠️     | Not tested - requires multiple devices |
| `refreshAfterCurrentMeterChange` | ⚠️     | Not tested - requires multiple devices |
| `openAllSpectroMeter`            | ⚠️     | Not tested - requires multiple devices |
| `closeAllSpectroMeter`           | ✅     | Closes all spectrometers               |
| `initializeAll`                  | ⚠️     | Not tested - requires multiple devices |

---

## **📋 Device Information Functions (9)**

| Function               | Status | Notes                             |
| ---------------------- | ------ | --------------------------------- |
| `getProductPN`         | ✅     | Returns "ATP33340000"             |
| `getProductSN`         | ✅     | Returns the device serial number |
| `getProductDate`       | ✅     | Returns "20240529"                |
| `getManufacturers`     | ✅     | Returns "Optosky AX2"             |
| `getVersion`           | ✅     | Returns "HV1.2LAST01"             |
| `getAttribute`         | ✅     | Returns 268435460 (device config) |
| `getProductPNBySerial` | ✅     | Product name by serial            |
| `getProductSNBySerial` | ✅     | Serial number by serial           |
| `getAttributeBySerial` | ✅     | Attributes by serial              |

---

## **🌡️ CCD Functions (6)**

| Function                | Status | Notes                          |
| ----------------------- | ------ | ------------------------------ |
| `getCCDFrequency`       | ✅     | Returns 0 Hz (fixed)           |
| `getCCDTecTemperature`  | ✅     | Returns 0.0°C (no TEC)         |
| `setCCDFrequency`       | 🚫     | Blocked - can damage sensor    |
| `setCCDTecTemperature`  | 🚫     | Blocked - requires calibration |
| `getCCDTecTEMPBySerial` | ⚠️     | Not tested - no TEC hardware   |
| `setCCDTecTEMPBySerial` | 🚫     | Blocked - requires calibration |

---

## **⏱️ Integration Time Functions (12)**

| Function                            | Status | Notes                 |
| ----------------------------------- | ------ | --------------------- |
| `getActualIntegrationTime`          | ✅     | Returns 10 μs         |
| `getIntegrationTimeMinimum`         | ✅     | Returns 1 μs          |
| `getIntegrationTimeMaximum`         | ✅     | Returns 65535 μs      |
| `getIntegrationTimeBase`            | ✅     | Returns 0 μs          |
| `getIntegrationTimeIncrement`       | ✅     | Returns 0 μs          |
| `getIntegrationTimeWaterAnalysis`   | ❌     | Not available         |
| `setIntegrationTime`                | ✅     | Sets integration time |
| `setIntegrationTimeWaterAnalysis`   | ❌     | Not available         |
| `getActualIntegrationTimeBySerial`  | ✅     | By serial number      |
| `getIntegrationTimeMinimumBySerial` | ✅     | By serial number      |
| `getIntegrationTimeMaximumBySerial` | ✅     | By serial number      |
| `setIntegrationTimeBySerial`        | ✅     | By serial number      |

---

## **📊 Pixel Functions (9)**

| Function                    | Status | Notes                         |
| --------------------------- | ------ | ----------------------------- |
| `getUsedPixelStart`         | ⚠️     | Returns -1 (fixed config)     |
| `getUsedPixelEnd`           | ⚠️     | Returns -1 (fixed config)     |
| `setUsedPixel`              | 🚫     | Blocked - affects calibration |
| `getPixelAmplifier`         | ⚠️     | Returns garbage value         |
| `setPixelAmplifier`         | ⚠️     | Not configurable              |
| `readPixelAccumulation`     | ✅     | Returns 0 (no accumulation)   |
| `setPixelAccumulation`      | ✅     | Sets but not effective        |
| `getUsedPixelStartBySerial` | ⚠️     | Returns 0 (inconsistent)      |
| `getUsedPixelEndBySerial`   | ⚠️     | Returns 0 (inconsistent)      |

---

## **📈 Spectrum Functions (15)**

| Function                             | Status | Notes                    |
| ------------------------------------ | ------ | ------------------------ |
| `getSpectrum`                        | ✅     | Acquires spectrum data   |
| `getDarkSpectrum`                    | ✅     | Acquires dark spectrum   |
| `ReadSpectrum`                       | ✅     | Reads spectrum structure |
| `getSpectrumDataReadyFlag`           | ✅     | Checks ready status      |
| `ClearSpectrumDataReadyFlag`         | ✅     | Clears ready flag        |
| `getSpectrumLaman`                   | ⚠️     | Started but invalid data |
| `getSpectrumTurnOffLamp`             | ⚠️     | Started but invalid data |
| `getDarkLaman`                       | ⚠️     | Started but invalid data |
| `getExtTrigSpectrum`                 | ⚠️     | Needs external trigger   |
| `getSpectrumdata`                    | 🔒     | Memory access violation  |
| `getSpectrumBySerial`                | ✅     | By serial number         |
| `getDarkSpectrumBySerial`            | ⚠️     | Not tested               |
| `getExtTrigSpectrumBySerial`         | ⚠️     | Not tested               |
| `readSpectrumBySerial`               | ✅     | By serial number         |
| `getSpectrumDataReadyFlagBySerial`   | ✅     | By serial number         |
| `clearSpectrumDataReadyFlagBySerial` | ✅     | By serial number         |

---

## **🔧 Calibration Functions (20)**

| Function                                            | Status | Notes                         |
| --------------------------------------------------- | ------ | ----------------------------- |
| `getDarkCorrectionCoefficient`                      | ✅     | Returns small correction      |
| `getNonlinearityCorrectionCoefficient`              | ✅     | Returns correction factor     |
| `getShapeCorrectionCoefficient`                     | ✅     | Returns minimal correction    |
| `getWavelengthCorrectionCoefficient`                | ✅     | Returns minimal correction    |
| `readDarkCoefficientsFromSpectrometer`              | ✅     | Reads from device memory      |
| `readNonlinearityCoefficientsFromSpectrometer`      | ✅     | Reads from device memory      |
| `readShapeCoefficientsFromSpectrometer`             | ✅     | Reads from device memory      |
| `readWavelengthCoefficientsFromSpectrometer`        | ✅     | Reads from device memory      |
| `setDarkCorrectionCoefficient`                      | 🚫     | Blocked - affects accuracy    |
| `setNonlinearityCorrectionCoefficient`              | 🚫     | Blocked - affects accuracy    |
| `setShapeCorrectionCoefficient`                     | 🚫     | Blocked - affects accuracy    |
| `setWavelengthCorrectionCoefficient`                | 🚫     | Blocked - affects accuracy    |
| `linearCalibration`                                 | 🚫     | Blocked - calibration routine |
| `linearCalibration_search`                          | 🚫     | Blocked - calibration routine |
| `shapeCalibration`                                  | 🚫     | Blocked - calibration routine |
| `writeDarkCoefficientsToSpectrometer`               | 🚫     | Blocked - permanent change    |
| `writeNonlinearityCoefficientsFromSpectrometer`     | 🚫     | Blocked - permanent change    |
| `writeShapeCoefficientsToSpectrometer`              | 🚫     | Blocked - permanent change    |
| `writeWavelengthCoefficientsToSpectrometer`         | 🚫     | Blocked - permanent change    |
| `writeWavelengthCoefficientsToSpectrometerBySerial` | 🚫     | Blocked - permanent change    |

---

## **📁 File Operations (4)**

| Function                   | Status | Notes                  |
| -------------------------- | ------ | ---------------------- |
| `ReadDarkFactorFromFile`   | ❌     | Always returns 0.0     |
| `ReadLinearFactorFromFile` | ❌     | Returns garbage values |
| `ReadShapeFactorFromFile`  | ❌     | Returns garbage values |
| `ReadWaveFactorFromFile`   | ❌     | Always returns 0.0     |

---

## **🌡️ Temperature Functions (3)**

| Function                     | Status | Notes                  |
| ---------------------------- | ------ | ---------------------- |
| `getCaseTEMP`                | ❌     | No temperature control |
| `getCaseTEMPBySerial`        | ❌     | No temperature control |
| `getCircuitboardTemperature` | ❌     | No temperature control |

---

## **📏 Wavelength Functions (2)**

| Function                | Status | Notes                     |
| ----------------------- | ------ | ------------------------- |
| `getWavelength`         | ✅     | Returns 400.28-1093.01 nm |
| `getWavelengthBySerial` | ✅     | By serial number          |

---

## **💧 Water Analysis Functions (4)**

| Function                      | Status | Notes                      |
| ----------------------------- | ------ | -------------------------- |
| `getAverageTimeWaterAnalysis` | ❌     | Returns 0 (not configured) |
| `getTracePointWaterAnalysis`  | ❌     | Returns -256 (error)       |
| `setAverageTimeWaterAnalysis` | ❌     | Not supported              |
| `setTracePointWaterAnalysis`  | ❌     | Not supported              |

---

## **🔄 Data Processing Functions (4)**

| Function              | Status | Notes                         |
| --------------------- | ------ | ----------------------------- |
| `dataProcess`         | ⚠️     | Not tested - needs valid data |
| `gaussFilter`         | ⚠️     | Not tested - needs valid data |
| `dataProcessBySerial` | 🔒     | Memory access violation       |
| `deductDark`          | ⚠️     | Not tested - needs valid data |

---

## **💡 Lamp/Laser Functions (6)**

| Function              | Status | Notes                         |
| --------------------- | ------ | ----------------------------- |
| `setLAMPEnable`       | ❌     | Not supported                 |
| `setLDPower`          | ❌     | No laser diode                |
| `setDelayLDTime`      | ✅     | Accepts delay values          |
| `setXenonLampDelay`   | ✅     | Accepts delay values          |
| `setXenonLampVoltage` | ❌     | Voltage control not available |
| `setXianDeng`         | ❌     | Not supported                 |

---

## **📊 Averaging Functions (2)**

| Function             | Status | Notes                |
| -------------------- | ------ | -------------------- |
| `setAverage`         | ✅     | Sets averaging count |
| `setAverageBySerial` | ✅     | By serial number     |

---

## **🔌 GPIO & Miscellaneous (15)**

| Function                    | Status | Notes                             |
| --------------------------- | ------ | --------------------------------- |
| `readGain`                  | ⚠️     | Returns 0.0 (no gain control)     |
| `readAngle`                 | ⚠️     | Returns 0.0 (no angle sensor)     |
| `getModbusInfo`             | ⚠️     | Returns 0 (no Modbus)             |
| `getSubSpectrometerCount`   | ⚠️     | Returns 0 (single unit)           |
| `getPower`                  | 🔒     | Memory access violation           |
| `GetWnd`                    | ⚠️     | Returns 0 (no window config)      |
| `setGPIOEnable`             | 🚫     | Blocked - unsafe GPIO control     |
| `setGPIOEnableBySerial`     | 🚫     | Blocked - unsafe GPIO control     |
| `setGain`                   | 🚫     | Blocked - can damage sensor       |
| `ChangeCommunicationMode`   | 🚫     | Blocked - critical system         |
| `SetDeviceProperty`         | 🚫     | Blocked - critical device setting |
| `SetWnd`                    | 🚫     | Blocked - affects acquisition     |
| `setdeductdarkstatus`       | 🚫     | Blocked - critical processing     |
| `setlinearpowerarray`       | 🚫     | Blocked - corrupts calibration    |
| `setnonlinearcorrectstatus` | 🚫     | Blocked - affects linearity       |

---

## **⚙️ Hardware Config Functions (7)**

| Function             | Status | Notes                                    |
| -------------------- | ------ | ---------------------------------------- |
| `setHardwareVersion` | 🚫     | Blocked - corrupts firmware ID           |
| `setModelNum`        | 🚫     | Blocked - corrupts model info            |
| `setProductDate`     | 🚫     | Blocked - corrupts manufacturing records |
| `setProductPN`       | 🚫     | Blocked - corrupts part number           |
| `setProductSN`       | 🚫     | Blocked - corrupts unique ID             |
| `getSlitSize`        | ✅     | Returns 0.0 (not configured)             |
| `setSlitSize`        | 🚫     | Blocked - affects optical calibration    |

---

## **📊 Summary Statistics**

| Category                  | Total   | Working | Not Tested | Not Working | Blocked | Memory Unsafe |
| ------------------------- | ------- | ------- | ---------- | ----------- | ------- | ------------- |
| **Device Control**        | 18      | 12      | 5          | 1           | 0       | 0             |
| **Device Information**    | 9       | 9       | 0          | 0           | 0       | 0             |
| **CCD Functions**         | 6       | 2       | 1          | 0           | 3       | 0             |
| **Integration Time**      | 12      | 10      | 0          | 2           | 0       | 0             |
| **Pixel Functions**       | 9       | 2       | 6          | 0           | 1       | 0             |
| **Spectrum Functions**    | 15      | 8       | 5          | 0           | 0       | 2             |
| **Calibration Functions** | 20      | 8       | 0          | 0           | 12      | 0             |
| **File Operations**       | 4       | 0       | 0          | 4           | 0       | 0             |
| **Temperature Functions** | 3       | 0       | 0          | 3           | 0       | 0             |
| **Wavelength Functions**  | 2       | 2       | 0          | 0           | 0       | 0             |
| **Water Analysis**        | 4       | 0       | 0          | 4           | 0       | 0             |
| **Data Processing**       | 4       | 0       | 3          | 0           | 0       | 1             |
| **Lamp/Laser Functions**  | 6       | 2       | 0          | 4           | 0       | 0             |
| **Averaging Functions**   | 2       | 2       | 0          | 0           | 0       | 0             |
| **GPIO & Miscellaneous**  | 15      | 0       | 5          | 0           | 9       | 1             |
| **Hardware Config**       | 7       | 1       | 0          | 0           | 6       | 0             |
| **TOTAL**                 | **130** | **56**  | **25**     | **14**      | **31**  | **4**         |

---

## **🎯 Quick Decision Matrix**

### **✅ Safe to Use (56 functions)**

- All device information functions
- Most integration time functions
- Basic spectrum acquisition
- Wavelength functions
- Averaging functions

### **⚠️ Use with Caution (25 functions)**

- Multi-device functions (need multiple hardware)
- Specialized spectrum modes
- Data processing (need valid data)
- Hardware-specific features

### **🚫 Never Use (31 functions)**

- All calibration setters
- Hardware identity setters
- GPIO control functions
- Critical system functions

### **🔒 Memory Unsafe (4 functions)**

- `getSpectrumdata`
- `dataProcessBySerial`
- `getPower`
- Avoid at all costs

---

## **📋 Device Information**

- **Model**: ATP33340000
- **Serial**: _(device serial number)_
- **Manufacturer**: Optosky AX2
- **Version**: HV1.2LAST01
- **Date**: 20240529
- **Attributes**: 268435460

---

_Test Environment: Windows 10, Python 3.x_
_Hardware: Single Optosky Spectrometer_
