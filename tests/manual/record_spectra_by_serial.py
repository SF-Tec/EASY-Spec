#=============================================================================================
# ===== COMPLETE MEASUREMENT WORKFLOWS USING HIGH-LEVEL API ===================================
#=============================================================================================
#
# This test demonstrates the high-level API with input validation and type conversion.
# The API trusts DLL outputs and lets hardware errors bubble up naturally:
# - Input validation (parameters we send TO the DLL)
# - Type conversion (C types to Pythonic types)
# - No output validation (trusts the hardware driver)
# - Hardware errors bubble up naturally (no artificial error handling)

from typing import Any

import matplotlib.pyplot as plt

from easy_spec import EasySpec, managed_spectrometer


def main() -> None:
    """Main test function using high-level API - matches original core flow."""
    results: dict[str, Any] = {}

    try:
        # Step 1: Find all connected devices (matches original)
        print("Searching for connected spectrometers...")
        connected_serials = EasySpec.discover_spectrometers()

        if not connected_serials:
            print("ERROR: No spectrometers detected")
            return

        # Test parameters (matches original)
        integration_time = 10  # microseconds
        averaging = 3
        sensor_size = 4096

        # Use the first spectrometer (matches original)
        serial = connected_serials[0]
        print(f"Opened spectrometer: {serial}")

        # Step 2: Open and initialize spectrometer (matches original flow)
        print("Opening and initializing spectrometer...")
        with managed_spectrometer(serial):
            # Initialize the spectrometer (matches original)
            EasySpec.initialize_spectrometer(serial)
            print(f"Initialized spectrometer: {serial}")

            # Note: High-level API now handles averaging internally in acquire_spectrum
            # (sets averaging, clears flag, starts acquisition, waits for ready, reads data)

            print(f"Sensor size: {sensor_size}")

            # Step 3: Acquire spectrum (matches original flow but simplified)
            print("Acquiring spectrum...")
            try:
                # High-level API handles: clear flag, start acquisition, wait for ready, read data
                spectrum = EasySpec.acquire_spectrum(
                    serial=serial,
                    integration_time=integration_time,
                    array_size=sensor_size,
                    average_count=averaging
                )
                print(f"Spectrum acquired successfully: {len(spectrum)} data points")
                print(f"Spectrum range: {min(spectrum):.2f} to {max(spectrum):.2f}")

            except Exception as e:
                print(f"ERROR: Failed to acquire spectrum: {e}")
                return

            # Step 4: Get wavelength calibration (matches original)
            print("Getting wavelength calibration...")
            try:
                wavelengths = EasySpec.get_wavelengths(serial, sensor_size)
                print(f"Wavelength calibration: {len(wavelengths)} points")
                print(f"Wavelength range: {min(wavelengths):.2f} to {max(wavelengths):.2f} nm")

            except Exception as e:
                print(f"ERROR: Failed to get wavelength calibration: {e}")
                return

            # Step 5: Plot the spectrum (matches original exactly)
            print("Plotting spectrum...")
            plt.figure(figsize=(12, 6))
            plt.plot(wavelengths, spectrum, 'b-', linewidth=1)
            plt.xlabel('Wavelength (nm)')
            plt.ylabel('Intensity')
            plt.title(f'Spectrum from {serial} (Integration: {integration_time} μs, Averaging: {averaging})')
            plt.grid(True, alpha=0.3)
            plt.tight_layout()
            plt.show()

        print("Test completed successfully!")

    except Exception as e:
        print(f"ERROR: Test failed - {e}")
        import traceback
        traceback.print_exc()


def test_dark_spectrum() -> None:
    """Test dark spectrum acquisition."""
    try:
        print("\n=== Testing Dark Spectrum Acquisition ===")
        connected_serials = EasySpec.discover_spectrometers()

        if not connected_serials:
            print("ERROR: No spectrometers detected")
            return

        serial = connected_serials[0]
        integration_time = 10
        sensor_size = 4096

        with managed_spectrometer(serial):
            EasySpec.initialize_spectrometer(serial)

            # Acquire dark spectrum
            dark_spectrum = EasySpec.acquire_dark_spectrum(
                serial=serial,
                integration_time=integration_time,
                array_size=sensor_size,
                average_count=3
            )

            print(f"Dark spectrum acquired: {len(dark_spectrum)} data points")
            print(f"Dark spectrum range: {min(dark_spectrum):.2f} to {max(dark_spectrum):.2f}")

            # Plot dark spectrum
            wavelengths = EasySpec.get_wavelengths(serial, sensor_size)
            plt.figure(figsize=(12, 6))
            plt.plot(wavelengths, dark_spectrum, 'r-', linewidth=1)
            plt.xlabel('Wavelength (nm)')
            plt.ylabel('Dark Intensity')
            plt.title(f'Dark Spectrum from {serial} (Integration: {integration_time} μs)')
            plt.grid(True, alpha=0.3)
            plt.tight_layout()
            plt.show()

    except Exception as e:
        print(f"ERROR: Dark spectrum test failed - {e}")


def test_quick_device_info() -> None:
    """Test quick device information retrieval."""
    try:
        print("\n=== Testing Quick Device Info ===")
        connected_serials = EasySpec.discover_spectrometers()

        if not connected_serials:
            print("ERROR: No spectrometers detected")
            return

        serial = connected_serials[0]

        # Test basic device info (doesn't require opening device)
        basic_info = EasySpec.quick_device_info(serial)
        print(f"Basic device info: {basic_info}")

        # Test comprehensive device info (opens and closes device automatically)
        full_info = EasySpec.quick_device_info_full(serial)
        print(f"Full device info: {full_info}")

    except Exception as e:
        print(f"ERROR: Quick device info test failed - {e}")


if __name__ == "__main__":
    print("EASY-Spec High-Level API Test")
    print("=" * 50)

    # Run main test
    main()

    # Run additional tests
    test_dark_spectrum()
    test_quick_device_info()

    print("\nAll tests completed!")
