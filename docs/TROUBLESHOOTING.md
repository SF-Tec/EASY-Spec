# Troubleshooting

Start with `easy-spec test-device <serial>`: it checks discovery, connection, initialisation and information retrieval, and stops at the first step that fails. Details of every CLI run are in `easy-spec.log` in the current directory.

## `import easy_spec` fails: "Could not find Driver.dll"

The driver is loaded when the package is imported.

1. Get the driver from Optosky (it comes with the spectrometer SDK). It is not included in EASY-Spec.
2. Use the right file for your Python: `Driver.dll` for 64-bit Python, `Driver0322_32.dll` for 32-bit Python. Check with `python -c "import sys; print(sys.maxsize > 2**32)"` (`True` = 64-bit).
3. Make it findable: set `OPTOSKY_DLL_PATH` to the file or its folder, or put it in the `easy_spec` package folder, the current directory, or a folder on `PATH`.
4. Keep any other DLLs from the SDK in the same folder as the driver.

## Driver found but fails to load (`OSError`)

- Bitness mismatch between Python and the DLL (see step 2 above).
- A DLL the driver depends on is missing from the driver's folder.
- Python on Windows on ARM: use an x64 Python with the x64 driver.

## No devices found (exit code 1)

1. Check the USB cable and that the spectrometer is powered.
2. Check Windows Device Manager: the device should appear without warnings. If not, install the Optosky USB driver from the SDK.
3. Close other software that may be using the spectrometer (for example the vendor's application).
4. Unplug and reconnect, or try another USB port.

## "Device '…' not found"

The serial you typed does not match a connected device. Run `easy-spec list-devices` and copy the serial exactly.

## "Invalid serial number format"

Serials must be 4–20 characters: letters, digits, `_` or `-`.

## "Device '…' is not open and initialized"

From Python, open **and** initialise before acquiring:

```python
with managed_spectrometer(serial):
    EasySpec.initialize_spectrometer(serial)
    ...
```

## Acquisition never finishes

Acquisition waits for the device's "spectrum ready" flag with no timeout.
- Check that the integration time is what you expect. It is in **microseconds**: `-i 10000` is 10 ms, `-i 10000000` is 10 s.
- With averaging, the total time is about `average_count × integration time`.
- If the device stopped responding, stop the program (Ctrl+C), reconnect the device and run `test-device`.

## Spectrum looks wrong

- **Flat at about 65 000 counts:** saturated. Reduce the integration time or the light.
- **Very low signal:** increase the integration time or check the light path. `acquire-white` warns below a mean of 1000 counts.
- **Wrong length / "Data validation failed":** `array_size` (default 2048) must match the detector's pixel count. Check it with `easy-spec device-info`.
- **Noisy:** use averaging (`-a 5` or more).

## Exit code 4 ("Error: …")

An unexpected error. The message and `easy-spec.log` show the cause.

## `multi-acquire` ends with exit code 2

At least one device failed; the others were still measured and exported. The summary and the log show which device failed and why.

## `--combine-mode as-is` falls back to `stitch`

`as-is` needs all devices to have the same number of pixels and wavelengths within 0.5 nm. Otherwise the CLI uses `stitch` and says so. See [WAVELENGTH_STITCHING_IMPLEMENTATION.md](WAVELENGTH_STITCHING_IMPLEMENTATION.md).

## `--output` fails with "No such file or directory"

The folder in `--output` must already exist. (`multi-acquire --output-dir` creates its folder.)
