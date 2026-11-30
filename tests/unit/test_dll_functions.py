"""
Test to check which functions are actually exported from the DLL.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from easy_spec.core import Core


def test_dll_functions():
    """Test which functions are actually available in the DLL."""
    print("🔍 Testing DLL function availability...")

    core = Core()
    lib = core.get_lib()

    # List of functions to test
    functions_to_test = [
        'openSpectraMeter',
        'closeSpectraMeter',
        'initialize',
        'getSpectrum',
        'getDarkSpectrum',
        'ReadSpectrum',
        'getSpectrumDataReadyFlag',
        'setAverage',
        'setIntegrationTime',
        'getActualIntegrationTime',
        'getIntegrationTimeMaximum',
        'getIntegrationTimeMinimum',
        'getProductDate',
        'getProductPN',
        'getProductSN',
        'getWavelength',
        'getAttribute',
        'getCCDTecTemperature',
        'setCCDTecTemperature',
        'findSpectraMeters',
        'switchSpectraMeters',
        'findSpectraMeterBySerial',
        'getExtTrigSpectrum',
        'stopexttrig',
        'closeAllSpectroMeter',
        'closeSpectroMeterBySerial',
        'openAllSpectroMeter',
        'openSpectroMeterBySerial',
        'initializeBySerial',
        'initializeAll',
        'setIntegrationTimeBySerial',
        'getSpectrumBySerial',
        'readSpectrumBySerial',
        'getSpectrumDataReadyFlagBySerial',
        'clearSpectrumDataReadyFlagBySerial',
        'getDarkSpectrumBySerial',
        'getProductPNBySerial',
        'getActualIntegrationTimeBySerial',
        'getIntegrationTimeMaximumBySerial',
        'getIntegrationTimeMinimumBySerial',
        'getWavelengthBySerial',
        'setGPIOEnableBySerial',
        'getAttributeBySerial',
        'getCCDTecTEMPBySerial',
        'setCCDTecTEMPBySerial',
        'getUsedPixelStart',
        'getUsedPixelEnd',
        'dataProcess',
        'getExtTrigSpectrumBySerial',
        'stopExtTrigBySerial',
        'getPixelCount',
        'getPixelCountBySerial'
    ]

    available_functions = []
    missing_functions = []

    for func_name in functions_to_test:
        try:
            # Try to access the function
            func = getattr(lib, func_name)
            available_functions.append(func_name)
            print(f"✅ {func_name}")
        except AttributeError:
            missing_functions.append(func_name)
            print(f"❌ {func_name}")

    print("\n📊 Results:")
    print(f"✅ Available: {len(available_functions)} functions")
    print(f"❌ Missing: {len(missing_functions)} functions")

    if missing_functions:
        print("\n❌ Missing functions:")
        for func in missing_functions:
            print(f"   - {func}")

    return available_functions, missing_functions

if __name__ == "__main__":
    test_dll_functions()
