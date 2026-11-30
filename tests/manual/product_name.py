import os
import sys

# Add project root directory to path for imports
# Go up two levels: tests/manual/ -> tests/ -> project_root/
project_root = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
sys.path.insert(0, project_root)

from easy_spec.core import Core

try:
    # 1. Initialize core (automatic)
    print("🔧 Initializing core...")
    core = Core()

    if not core.is_dll_loaded():
        print("❌ DLL failed to load")
        exit(1)

    print("✅ Core initialized successfully")

    # 2. Discover devices
    print("🔍 Discovering devices...")
    devices = core.find_all_spectrometers()

    if not devices:
        print("❌ No devices found")
        exit(1)

    print(f"✅ Found {len(devices)} device(s)")
    device_serial = devices[0]
    print(f"🎯 Using device: {device_serial}")

    # 3. Connect to device using by-serial variants
    print("🔗 Connecting to device...")
    if not core.open_spectrometer_by_serial(device_serial):
        print("❌ Failed to open device")
        exit(1)

    print("✅ Device opened successfully")

    # Initialize device
    init_result = core.initialize_by_serial(device_serial)
    if init_result != 0:
        print(f"❌ Failed to initialize device (error: {init_result})")
        exit(1)

    print("✅ Device initialized successfully")

    # 4. Now getProductPN will work using by-serial variant
    print("📋 Getting product name...")
    product_name = core.get_product_name_by_serial(device_serial)

    if product_name:
        print(f"✅ Product name: {product_name}")
    else:
        print("❌ Failed to get product name")
        exit(1)

except Exception as e:
    print(f"❌ Error: {e}")
    exit(1)
