import os
import sys

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from easy_spec.core import Core


def test_all_functions() -> None:
    """Test all functions in the same order as the ctypes test file."""

    # Initialize core
    print("🔧 Initializing core...")
    try:
        core = Core()
        if not core.is_dll_loaded():
            print("❌ DLL failed to load")
            return
        print("✅ Core initialized successfully")
    except Exception as e:
        print(f"❌ Core initialization failed: {e}")
        return

    # Get first device for serial-specific tests
    print("\n🔍 Getting first device...")
    try:
        devices = core.find_all_spectrometers()
        serial = devices[0] if devices else None
        if serial:
            print(f"✅ Using device: {serial}")
        else:
            print("ℹ️  No devices found - serial-specific tests will be skipped")
    except Exception as e:
        print(f"❌ Device discovery failed: {e}")
        serial = None

    print("\n" + "="*50)
    print("1. DEVICE CONTROL FUNCTIONS")
    print("="*50)

    # 1. DEVICE CONTROL FUNCTIONS
    try:
        core.find_spectrometer()
        print("findSpectraMeter - WORKING")
    except:
        print("findSpectraMeter - NOT WORKING")

    try:
        core.find_all_spectrometers()
        print("findSpectraMeters - WORKING")
    except:
        print("findSpectraMeters - NOT WORKING")

    try:
        core.open_all_spectrometers()
        print("openAllSpectroMeter - WORKING")
    except:
        print("openAllSpectroMeter - NOT WORKING")

    try:
        core.open_spectrometer()
        print("openSpectraMeter - WORKING")
    except:
        print("openSpectraMeter - NOT WORKING")

    try:
        core.close_all_spectrometers()
        print("closeAllSpectroMeter - WORKING")
    except:
        print("closeAllSpectroMeter - NOT WORKING")

    try:
        core.close_spectrometer()
        print("closeSpectraMeter - WORKING")
    except:
        print("closeSpectraMeter - NOT WORKING")

    try:
        core.initialize()
        print("initialize - WORKING")
    except:
        print("initialize - NOT WORKING")

    try:
        core.initialize_all()
        print("initializeAll - WORKING")
    except:
        print("initializeAll - NOT WORKING")

    try:
        core.switch_to_spectrometer("0")  # Using string "0" as in ctypes test
        print("switchSpectraMeters - WORKING")
    except:
        print("switchSpectraMeters - NOT WORKING")

    # Note: setCurrentMeter, refreshAfterCurrentMeterChange, startScan not in easy_spec
    print("setCurrentMeter - NOT IMPLEMENTED")
    print("refreshAfterCurrentMeterChange - NOT IMPLEMENTED")
    print("startScan - NOT IMPLEMENTED")

    try:
        core.stop_external_trigger()
        print("stopexttrig - WORKING")
    except:
        print("stopexttrig - NOT WORKING")

    if serial:
        try:
            core.find_spectrometer_by_serial(serial)
            print("findSpectraMeterBySerial - WORKING")
        except:
            print("findSpectraMeterBySerial - NOT WORKING")

        try:
            core.open_spectrometer_by_serial(serial)
            print("openSpectroMeterBySerial - WORKING")
        except:
            print("openSpectroMeterBySerial - NOT WORKING")

        try:
            core.close_spectrometer_by_serial(serial)
            print("closeSpectroMeterBySerial - WORKING")
        except:
            print("closeSpectroMeterBySerial - NOT WORKING")

        try:
            core.initialize_by_serial(serial)
            print("initializeBySerial - WORKING")
        except:
            print("initializeBySerial - NOT WORKING")

        try:
            core.stop_external_trigger_by_serial(serial)
            print("stopExtTrigBySerial - WORKING")
        except:
            print("stopExtTrigBySerial - NOT WORKING")

    print("\n" + "="*50)
    print("2. DEVICE INFORMATION FUNCTIONS")
    print("="*50)

    # 2. DEVICE INFORMATION FUNCTIONS
    try:
        core.get_product_name()
        print("getProductPN - WORKING")
    except:
        print("getProductPN - NOT WORKING")

    try:
        core.get_product_serial()
        print("getProductSN - WORKING")
    except:
        print("getProductSN - NOT WORKING")

    try:
        core.get_product_date()
        print("getProductDate - WORKING")
    except:
        print("getProductDate - NOT WORKING")

    # Note: getManufacturers, getVersion not in easy_spec
    print("getManufacturers - NOT IMPLEMENTED")
    print("getVersion - NOT IMPLEMENTED")

    try:
        core.get_spectrometer_attributes()
        print("getAttribute - WORKING")
    except:
        print("getAttribute - NOT WORKING")

    if serial:
        try:
            core.get_product_name_by_serial(serial)
            print("getProductPNBySerial - WORKING")
        except:
            print("getProductPNBySerial - NOT WORKING")

        try:
            core.get_product_serial_by_serial(serial)  # Assuming this exists
            print("getProductSNBySerial - WORKING")
        except:
            print("getProductSNBySerial - NOT WORKING")

        try:
            core.get_spectrometer_attributes_by_serial(serial)
            print("getAttributeBySerial - WORKING")
        except:
            print("getAttributeBySerial - NOT WORKING")

    print("\n" + "="*50)
    print("3. CCD FUNCTIONS")
    print("="*50)

    # 3. CCD FUNCTIONS
    # Note: getCCDFrequency, setCCDFrequency not in easy_spec
    print("getCCDFrequency - NOT IMPLEMENTED")
    print("setCCDFrequency - BLOCKED")

    try:
        core.get_ccd_temperature()
        print("getCCDTecTemperature - WORKING")
    except:
        print("getCCDTecTemperature - NOT WORKING")

    print("setCCDTecTemperature - BLOCKED")

    if serial:
        try:
            core.get_ccd_temperature_by_serial(serial)
            print("getCCDTecTEMPBySerial - WORKING")
        except:
            print("getCCDTecTEMPBySerial - NOT WORKING")

        print("setCCDTecTEMPBySerial - BLOCKED")

    print("\n" + "="*50)
    print("4. INTEGRATION TIME FUNCTIONS")
    print("="*50)

    # 4. INTEGRATION TIME FUNCTIONS
    try:
        core.get_actual_integration_time()
        print("getActualIntegrationTime - WORKING")
    except:
        print("getActualIntegrationTime - NOT WORKING")

    # Note: getIntegrationTimeBase, getIntegrationTimeIncrement not in easy_spec
    print("getIntegrationTimeBase - NOT IMPLEMENTED")
    print("getIntegrationTimeIncrement - NOT IMPLEMENTED")

    try:
        core.get_integration_time_maximum()
        print("getIntegrationTimeMaximum - WORKING")
    except:
        print("getIntegrationTimeMaximum - NOT WORKING")

    try:
        core.get_integration_time_minimum()
        print("getIntegrationTimeMinimum - WORKING")
    except:
        print("getIntegrationTimeMinimum - NOT WORKING")

    # Note: getIntegrationTimeWaterAnalysis not in easy_spec
    print("getIntegrationTimeWaterAnalysis - NOT IMPLEMENTED")

    try:
        core.set_integration_time(1000)
        print("setIntegrationTime - WORKING")
    except:
        print("setIntegrationTime - NOT WORKING")

    # Note: setIntegrationTimeWaterAnalysis not in easy_spec
    print("setIntegrationTimeWaterAnalysis - NOT IMPLEMENTED")

    if serial:
        try:
            core.get_actual_integration_time_by_serial(serial)
            print("getActualIntegrationTimeBySerial - WORKING")
        except:
            print("getActualIntegrationTimeBySerial - NOT WORKING")

        try:
            core.get_integration_time_maximum_by_serial(serial)
            print("getIntegrationTimeMaximumBySerial - WORKING")
        except:
            print("getIntegrationTimeMaximumBySerial - NOT WORKING")

        try:
            core.get_integration_time_minimum_by_serial(serial)
            print("getIntegrationTimeMinimumBySerial - WORKING")
        except:
            print("getIntegrationTimeMinimumBySerial - NOT WORKING")

        try:
            core.set_integration_time_by_serial(serial, 1000)
            print("setIntegrationTimeBySerial - WORKING")
        except:
            print("setIntegrationTimeBySerial - NOT WORKING")

    print("\n" + "="*50)
    print("5. PIXEL FUNCTIONS")
    print("="*50)

    # 5. PIXEL FUNCTIONS
    try:
        core.get_used_pixel_end()
        print("getUsedPixelEnd - WORKING")
    except:
        print("getUsedPixelEnd - NOT WORKING")

    try:
        core.get_used_pixel_start()
        print("getUsedPixelStart - WORKING")
    except:
        print("getUsedPixelStart - NOT WORKING")

    print("setUsedPixel - BLOCKED")

    # Note: getPixelAmplifier, setPixelAmplifier, readPixelAccumulation, setPixelAccumulation not in easy_spec
    print("getPixelAmplifier - NOT IMPLEMENTED")
    print("setPixelAmplifier - NOT IMPLEMENTED")
    print("readPixelAccumulation - NOT IMPLEMENTED")
    print("setPixelAccumulation - NOT IMPLEMENTED")

    if serial:
        # Note: getUsedPixelEndBySerial, getUsedPixelStartBySerial not in easy_spec
        print("getUsedPixelEndBySerial - NOT IMPLEMENTED")
        print("getUsedPixelStartBySerial - NOT IMPLEMENTED")

    print("\n" + "="*50)
    print("6. SPECTRUM FUNCTIONS")
    print("="*50)

    # 6. SPECTRUM FUNCTIONS
    try:
        core.get_spectrum(1000)
        print("getSpectrum - WORKING")
    except:
        print("getSpectrum - NOT WORKING")

    try:
        core.get_dark_spectrum(1000)
        print("getDarkSpectrum - WORKING")
    except:
        print("getDarkSpectrum - NOT WORKING")

    try:
        core.get_external_trigger_spectrum(1000)
        print("getExtTrigSpectrum - WORKING")
    except:
        print("getExtTrigSpectrum - NOT WORKING")

    # Note: getSpectrumLaman, getSpectrumTurnOffLamp, getSpectrumdata not in easy_spec
    print("getSpectrumLaman - NOT IMPLEMENTED")
    print("getSpectrumTurnOffLamp - NOT IMPLEMENTED")
    print("getSpectrumdata - NOT IMPLEMENTED")

    try:
        core.read_spectrum()
        print("ReadSpectrum - WORKING")
    except:
        print("ReadSpectrum - NOT WORKING")

    # Note: getDarkLaman not in easy_spec
    print("getDarkLaman - NOT IMPLEMENTED")

    try:
        core.get_spectrum_ready_flag()
        print("getSpectrumDataReadyFlag - WORKING")
    except:
        print("getSpectrumDataReadyFlag - NOT WORKING")

    # Note: ClearSpectrumDataReadyFlag not in easy_spec
    print("ClearSpectrumDataReadyFlag - NOT IMPLEMENTED")

    if serial:
        try:
            core.get_spectrum_by_serial(serial, 1000)
            print("getSpectrumBySerial - WORKING")
        except:
            print("getSpectrumBySerial - NOT WORKING")

        try:
            core.get_dark_spectrum_by_serial(serial, 1000)
            print("getDarkSpectrumBySerial - WORKING")
        except:
            print("getDarkSpectrumBySerial - NOT WORKING")

        try:
            core.get_external_trigger_spectrum_by_serial(serial, 1000)
            print("getExtTrigSpectrumBySerial - WORKING")
        except:
            print("getExtTrigSpectrumBySerial - NOT WORKING")

        try:
            core.read_spectrum_by_serial(serial, 4096)  # Assuming 4096 as default size
            print("readSpectrumBySerial - WORKING")
        except:
            print("readSpectrumBySerial - NOT WORKING")

        try:
            core.get_spectrum_ready_flag_by_serial(serial)
            print("getSpectrumDataReadyFlagBySerial - WORKING")
        except:
            print("getSpectrumDataReadyFlagBySerial - NOT WORKING")

        try:
            core.clear_spectrum_ready_flag_by_serial(serial)
            print("clearSpectrumDataReadyFlagBySerial - WORKING")
        except:
            print("clearSpectrumDataReadyFlagBySerial - NOT WORKING")

    print("\n" + "="*50)
    print("7. CALIBRATION AND CORRECTION - ALL BLOCKED FOR SAFETY")
    print("="*50)

    # 7. CALIBRATION AND CORRECTION - ALL BLOCKED FOR SAFETY
    print("getDarkCorrectionCoefficient - BLOCKED")
    print("getNonlinearityCorrectionCoefficient - BLOCKED")
    print("getShapeCorrectionCoefficient - BLOCKED")
    print("getWavelengthCorrectionCoefficient - BLOCKED")
    print("setDarkCorrectionCoefficient - BLOCKED")
    print("setNonlinearityCorrectionCoefficient - BLOCKED")
    print("setShapeCorrectionCoefficient - BLOCKED")
    print("setWavelengthCorrectionCoefficient - BLOCKED")
    print("linearCalibration - BLOCKED")
    print("linearCalibration_search - BLOCKED")
    print("shapeCalibration - BLOCKED")
    print("readDarkCoefficientsFromSpectrometer - BLOCKED")
    print("readNonlinearityCoefficientsFromSpectrometer - BLOCKED")
    print("readShapeCoefficientsFromSpectrometer - BLOCKED")
    print("readWavelengthCoefficientsFromSpectrometer - BLOCKED")
    print("writeDarkCoefficientsToSpectrometer - BLOCKED")
    print("writeNonlinearityCoefficientsFromSpectrometer - BLOCKED")
    print("writeShapeCoefficientsToSpectrometer - BLOCKED")
    print("writeWavelengthCoefficientsToSpectrometer - BLOCKED")

    if serial:
        print("writeWavelengthCoefficientsToSpectrometerBySerial - BLOCKED")

    print("\n" + "="*50)
    print("8. FILE OPERATIONS")
    print("="*50)

    # 8. FILE OPERATIONS
    # Note: File operations not implemented in easy_spec
    print("ReadDarkFactorFromFile - NOT IMPLEMENTED")
    print("ReadLinearFactorFromFile - NOT IMPLEMENTED")
    print("ReadShapeFactorFromFile - NOT IMPLEMENTED")
    print("ReadWaveFactorFromFile - NOT IMPLEMENTED")

    print("\n" + "="*50)
    print("9. TEMPERATURE FUNCTIONS")
    print("="*50)

    # 9. TEMPERATURE FUNCTIONS
    # Note: getCaseTEMP, getCircuitboardTemperature not in easy_spec
    print("getCaseTEMP - NOT IMPLEMENTED")
    print("getCircuitboardTemperature - NOT IMPLEMENTED")

    if serial:
        # Note: getCaseTEMPBySerial not in easy_spec
        print("getCaseTEMPBySerial - NOT IMPLEMENTED")

    print("\n" + "="*50)
    print("10. WAVELENGTH FUNCTIONS")
    print("="*50)

    # 10. WAVELENGTH FUNCTIONS
    try:
        core.get_wavelength(4096)  # Assuming 4096 as default size
        print("getWavelength - WORKING")
    except:
        print("getWavelength - NOT WORKING")

    if serial:
        try:
            core.get_wavelength_by_serial(serial, 4096)  # Assuming 4096 as default size
            print("getWavelengthBySerial - WORKING")
        except:
            print("getWavelengthBySerial - NOT WORKING")

    print("\n" + "="*50)
    print("11. WATER ANALYSIS FUNCTIONS")
    print("="*50)

    # 11. WATER ANALYSIS FUNCTIONS
    # Note: Water analysis functions not in easy_spec
    print("getAverageTimeWaterAnalysis - NOT IMPLEMENTED")
    print("getTracePointWaterAnalysis - NOT IMPLEMENTED")
    print("setAverageTimeWaterAnalysis - NOT IMPLEMENTED")
    print("setTracePointWaterAnalysis - NOT IMPLEMENTED")

    print("\n" + "="*50)
    print("12. DATA PROCESSING FUNCTIONS")
    print("="*50)

    # 12. DATA PROCESSING FUNCTIONS
    # Note: gaussFilter, deductDark not in easy_spec
    print("gaussFilter - NOT IMPLEMENTED")
    print("deductDark - NOT IMPLEMENTED")

    try:
        core.process_data([0] * 4096)  # Dummy data for testing
        print("dataProcess - WORKING")
    except:
        print("dataProcess - NOT WORKING")

    if serial:
        # Note: dataProcessBySerial not in easy_spec
        print("dataProcessBySerial - NOT IMPLEMENTED")

    print("\n" + "="*50)
    print("14. LAMP/LASER FUNCTIONS")
    print("="*50)

    # 14. LAMP/LASER FUNCTIONS
    # Note: Lamp/laser functions not in easy_spec
    print("setLAMPEnable - NOT IMPLEMENTED")
    print("setLDPower - NOT IMPLEMENTED")
    print("setDelayLDTime - NOT IMPLEMENTED")
    print("setXenonLampDelay - NOT IMPLEMENTED")
    print("setXenonLampVoltage - BLOCKED")
    print("setXianDeng - NOT IMPLEMENTED")

    print("\n" + "="*50)
    print("15. AVERAGING FUNCTIONS")
    print("="*50)

    # 15. AVERAGING FUNCTIONS
    try:
        core.set_averaging(1)
        print("setAverage - WORKING")
    except:
        print("setAverage - NOT WORKING")

    if serial:
        # Note: setAverageBySerial not in easy_spec
        print("setAverageBySerial - NOT IMPLEMENTED")

    print("\n" + "="*50)
    print("16. GPIO AND GAIN FUNCTIONS")
    print("="*50)

    # 16. GPIO AND GAIN FUNCTIONS
    # Note: Most GPIO and gain functions not in easy_spec
    print("setGPIOEnable - NOT IMPLEMENTED")
    print("readGain - NOT IMPLEMENTED")
    print("setGain - NOT IMPLEMENTED")
    print("readAngle - NOT IMPLEMENTED")

    if serial:
        try:
            core.set_gpio_enable_by_serial(serial, 1)
            print("setGPIOEnableBySerial - WORKING")
        except:
            print("setGPIOEnableBySerial - NOT WORKING")

    # Note: getSlitSize not in easy_spec
    print("getSlitSize - NOT IMPLEMENTED")

    print("\n" + "="*50)
    print("17. HARDWARE CONFIG FUNCTIONS - ALL BLOCKED")
    print("="*50)

    # 17. HARDWARE CONFIG FUNCTIONS - ALL BLOCKED
    print("setHardwareVersion - BLOCKED")
    print("setModelNum - BLOCKED")
    print("setProductDate - BLOCKED")
    print("setProductPN - BLOCKED")
    print("setProductSN - BLOCKED")
    print("setSlitSize - BLOCKED")

    print("\n" + "="*50)
    print("18. MISCELLANEOUS FUNCTIONS")
    print("="*50)

    # 18. MISCELLANEOUS FUNCTIONS
    # Note: Most miscellaneous functions not in easy_spec
    print("getModbusInfo - NOT IMPLEMENTED")
    print("getSubSpectrometerCount - NOT IMPLEMENTED")
    print("getPower - NOT IMPLEMENTED")
    print("GetWnd - NOT IMPLEMENTED")
    print("ChangeCommunicationMode - BLOCKED")
    print("SetDeviceProperty - BLOCKED")
    print("SetWnd - BLOCKED")

    print("\n" + "="*50)
    print("19. ADVANCED CONFIG FUNCTIONS - ALL BLOCKED FOR SAFETY")
    print("="*50)

    # 19. ADVANCED CONFIG FUNCTIONS - ALL BLOCKED FOR SAFETY
    print("setdeductdarkstatus - BLOCKED")
    print("setlinearpowerarray - BLOCKED")
    print("setnonlinearcorrectstatus - BLOCKED")

    print("\n" + "="*50)
    print("TEST COMPLETED")
    print("="*50)


if __name__ == "__main__":
    test_all_functions()
