#=============================================================================================
# ===== COMPLETE MEASUREMENT WORKFLOWS ======================================================
#=============================================================================================

import matplotlib.pyplot as plt

from easy_spec.core import Core

results = {}

try:
    # Step 1: Find all connected devices
    print("Searching for connected spectrometers...")
    connected_serials = Core.find_all_spectrometers()

    if not connected_serials:
        print("ERROR: No spectrometers detected")

    integration_time = 1000
    averaging = 3
    nickname = "vnir"

    result =Core.open_spectrometer_by_serial(connected_serials[0])
    print('open_spectrometer_by_serial')
    print(result)

    print(f"Opened spectrometer: {connected_serials[0]}")

    result = Core.initialize_by_serial(connected_serials[0])
    if result == 0:
        print(f"Initialized spectrometer: {connected_serials[0]}")
    else:
        print(f"ERROR: Failed to initialize spectrometer {connected_serials[0]} (code: {result})")

    result = Core.set_average_by_serial(connected_serials[0], averaging)
    if result:
        print(f"Set averaging to {averaging} for {connected_serials[0]}")
    else:
        print(f"ERROR: Failed to set averaging for {connected_serials[0]} (code: {result})")

    sensor_size = 4096

    print(f"Sensor size: {sensor_size}")

    # Clear the ready flag before starting acquisition (CRITICAL STEP!)
    result = Core.clear_spectrum_ready_flag_by_serial(connected_serials[0])

    if result:
        print(f"Spectrum flag cleared for {connected_serials[0]}")
    else:
        print(f"WARNING: Failed to clear spectrum flag for {connected_serials[0]}")

    result = Core.get_spectrum_by_serial(connected_serials[0], integration_time)
    if result == 1:
        print(f"Spectrum acquisition started for {connected_serials[0]} ({integration_time} μs)")
    else:
        print(f"ERROR: Failed to start spectrum acquisition for {connected_serials[0]} (code: {result})")

    result = 0
    while result == 0:
        result = Core.get_spectrum_ready_flag_by_serial(connected_serials[0])

    # Print only when ready or error
    status = "Ready" if result == 1 else f"Error/Unknown ({result})"
    print(f"Spectrum ready for {connected_serials[0]}: {result} ({status})")

    intensities = Core.read_spectrum_by_serial(connected_serials[0], sensor_size)
    print(f"intensities: {intensities[0]}, {intensities[-1]}")
    print(f"length of intensities: {len(intensities)}")

    wavelengths = Core.get_wavelength_by_serial(connected_serials[0], sensor_size)
    print(f"wavelengths: {wavelengths[0]}, {wavelengths[-1]}")
    print(f"length of wavelengths: {len(wavelengths)}")

    # Plot the spectrum
    plt.figure(figsize=(12, 6))
    plt.plot(wavelengths, intensities, 'b-', linewidth=1)
    plt.xlabel('Wavelength (nm)')
    plt.ylabel('Intensity')
    plt.title(f'Spectrum from {connected_serials[0]} (Integration: {integration_time} μs, Averaging: {averaging})')
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.show()
    Core.close_spectrometer_by_serial(connected_serials[0])

    # # Get device information and configuration
    # product_name = Core.get_product_name_by_serial(connected_serials[0])

    # attributes = Core.get_spectrometer_attributes_by_serial(connected_serials[0])

    # # Get integration time limits
    # min_time = Core.get_integration_time_minimum_by_serial(connected_serials[0])
    # max_time = Core.get_integration_time_maximum_by_serial(connected_serials[0])

    # # Set integration time (use a reasonable value within the range)
    # integration_time = min(max_time // 10, 100000)  # 10% of max or 100ms, whichever is smaller
    # Core.set_integration_time_by_serial(connected_serials[0], integration_time)

    # # Verify actual integration time
    # actual_time = Core.get_actual_integration_time_by_serial(connected_serials[0])

    # # TODO: get_sensor_size() is not available - using estimated size based on common spectrometers
    # # Try to get pixel information if available
    # # try:
    # #     pixel_start = Core.get_used_pixel_start()
    # #     pixel_end = Core.get_used_pixel_end()
    # #     sensor_size = pixel_end - pixel_start + 1
    # #     print(f"Calculated sensor size from pixels: {sensor_size}")
    # # except:
    # sensor_size = 2048  # Fallback to common size

    # print("Acquiring spectrum...")

    # # Start spectrum acquisition
    # spectrum = Core.get_spectrum_by_serial(connected_serials[0], integration_time)
    # print(f"Spectrum acquisition started for {connected_serials[0]}")

    # # Wait for acquisition to complete
    # print("Waiting for spectrum to be ready...")
    # import time
    # start_time = time.time()
    # max_wait = 60.0  # 60 seconds timeout

    # # while time.time() - start_time < max_wait:
    # ready_flag = Core.get_spectrum_ready_flag_by_serial(connected_serials[0])
    # while ready_flag == 0:
    #     time.sleep(0.1)  # Wait 100ms between checks
    #     ready_flag = Core.get_spectrum_ready_flag_by_serial(connected_serials[0])

    # status = "Ready" if ready_flag == 1 else f"Error/Unknown ({ready_flag})"
    # print(f"Spectrum ready for {connected_serials[0]}: {ready_flag} ({status})")

    # if ready_flag == 1:
    #     print(f"Ready flag: {ready_flag}")
    #     # break
    # # else:
    # #     print(f"ERROR: Timeout waiting for spectrum ready flag (waited {max_wait}s)")
    # #     ready_flag = 0

    # # Read spectrum data
    # intensities = Core.read_spectrum_by_serial(connected_serials[0], sensor_size)
    # print(f"Intensities: {intensities}")

    # # Get wavelength calibration
    # wavelengths = Core.get_wavelength_by_serial(connected_serials[0], sensor_size)
    # print(f"length of wavelengths: {len(wavelengths)}")

    # # Display spectrum information if available
    # if intensities:
    #     print(f"Spectrum data points: {len(intensities)}")
    #     non_zero_count = sum(1 for x in intensities if x != 0)
    #     print(f"Non-zero pixels: {non_zero_count}/{len(intensities)}")
    #     if non_zero_count > 0:
    #         print(f"Data range: {min(intensities)} to {max(intensities)}")
    #         print(f"Average intensity: {sum(intensities)/len(intensities):.2f}")

    # # Clean up
    # Core.close_spectrometer_by_serial(connected_serials[0])

except Exception as e:
    print(f"ERROR: Multi-device recording failed - {e}")
