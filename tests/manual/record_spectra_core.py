#=============================================================================================
# ===== COMPLETE MEASUREMENT WORKFLOWS ======================================================
#=============================================================================================

from easy_spec.core import Core

results = {}

try:
    # Step 1: Find all connected devices
    print("Searching for connected spectrometers...")
    connected_serials = Core.find_all_spectrometers()

    if not connected_serials:
        print("ERROR: No spectrometers detected")

    Core.open_spectrometer()

    product = Core.get_product_serial()
    print(f"Product: {product}")

    Core.initialize()

    print("Initialized device")

    attributes = Core.get_spectrometer_attributes()
    print(f"Attributes: {attributes}")

    print("Getting pixel start and end...")
    pixel_start = Core.get_used_pixel_start()
    print(f"Pixel start: {pixel_start}")
    pixel_end = Core.get_used_pixel_end()
    print(f"Pixel end: {pixel_end}")
    ccd_size = pixel_end - pixel_start + 1

    print(f"CCD size: {ccd_size}")

    Core.get_wavelength_by_serial(connected_serials[0], ccd_size)

except Exception as e:
    print(f"ERROR: Multi-device recording failed - {e}")
