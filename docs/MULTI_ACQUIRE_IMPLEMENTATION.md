# Multi-Device Acquisition

`easy-spec multi-acquire` measures the same sample with several spectrometers, for example a UV-VIS and an NIR device, and can combine the results into one file. Command options: [CLI_USAGE.md](CLI_USAGE.md#multi-device-acquisition).

## How it works

1. **Validate options.** `--format` must be `csv`, `json` or `both`; `--combine-mode` must be `stitch`, `interpolate` or `as-is`; `--wavelength-spacing` must be positive. Otherwise the command exits with code `3`.
2. **Choose devices.** All discovered devices, or the serials given with `--devices` (comma-separated). Requested serials that are not connected are reported and skipped. With no devices left, exit code `1`.
3. **Acquire, one device at a time.** For each device:
   - open (`managed_spectrometer`), initialise, read device information;
   - set the integration time (the same for all devices);
   - acquire with `Spectrum.acquire_spectrum` (averaging `--average-count` spectra);
   - read the wavelength axis from the device;
   - write the device's own files: CSV (+ sidecar) and/or JSON;
   - close the device.

   If a device fails, the error is logged, the device is marked as failed and the loop continues with the next one.
4. **Combine** (only with `--combined`). The successful devices are put on a common wavelength axis (see [WAVELENGTH_STITCHING_IMPLEMENTATION.md](WAVELENGTH_STITCHING_IMPLEMENTATION.md)) and written as:
   - `<timestamp>_<sample>_combined.csv`, one intensity column per device;
   - `<timestamp>_<sample>_combined.csv.meta.json`, with the devices and the stitching parameters;
   - `<timestamp>_<sample>_combined.json` (with `--format json` or `both`).
5. **Summary.** Number of devices, successes and failures. Exit code `0` if all succeeded, `2` if any failed.

## Timing and synchronisation

Devices are measured **sequentially**: each acquisition starts after the previous device has been read and closed. There is no hardware trigger between devices, so the spectra are not simultaneous. The time between devices depends on the integration time, averaging and the driver's open/initialise time. Each per-device file records its own export timestamp.

For a sample that changes during the measurement, take this delay into account.

## Python equivalent

```python
from easy_spec import EasySpec, managed_spectrometer

results = {}
for serial in EasySpec.discover_spectrometers():
    with managed_spectrometer(serial):
        EasySpec.initialize_spectrometer(serial)
        EasySpec.set_integration_time(serial, 10000)
        intensities = EasySpec.acquire_spectrum(serial, 10000, average_count=5)
        wavelengths = EasySpec.get_wavelengths(serial)
    results[serial] = (wavelengths, intensities)
```

To combine them, use the functions in `easy_spec.cli.wavelength_stitching` with NumPy arrays (see the stitching document).
