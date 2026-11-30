# EASY-Spec Architecture

EASY-Spec is organised in layers. Each layer only talks to the one below it.

```
easy-spec CLI            easy_spec/cli/        Commands, export formats, wavelength stitching
      │
High-level API           easy_spec/            Validation, state checks, averaging, clear errors
      │                  easy_spec/verifiers.py
      │
Core                     easy_spec/core/       One Python method per driver function
      │
CFFI                     easy_spec/core/core_base.py
      │
Optosky Driver.dll       (not included)        Vendor driver, talks to the spectrometer over USB
```

## Core layer (`easy_spec/core/`)

- **`core_base.py`** declares the driver's C functions and structures with CFFI (`ffi.cdef`, based on the vendor header `Driver_app.h`) and loads the driver once, in `CoreBase`, when the module is imported. All Core classes share that single library instance.
- The functions are grouped by domain, each in its own class:
  - `SpectrometerFunctions`: discovery, open/close, initialisation, product information
  - `SpectrumFunctions`: acquisition, ready flag, reading data, averaging, integration time
  - `CalibrationFunctions`: wavelengths, pixel information, driver-side data processing
  - `AdvancedFunctions`: CCD temperature, external trigger, GPIO
- **`Core`** combines the four groups by multiple inheritance (the pattern used in SFTec's earlier Pyvium project), so every driver function is available as `Core.<function>()`.
- **`constants.py`** holds buffer sizes, flags and error codes.
- Core methods convert C types to Python types but do **not** validate inputs. [CORE_MAPPING.md](CORE_MAPPING.md) maps each C function to its Python method.

## High-level API (`easy_spec/`)

- Four classes of static methods, all addressed by the device **serial number**: `Spectrometer`, `Spectrum`, `Calibration`, `Advanced`. `EasySpec` combines them.
- **`verifiers.py`** checks every input before it reaches the driver: serial format (4–20 characters `A-Z a-z 0-9 _ -`), integration time (positive integer), array size (1–4096), averaging count (1–1000), temperature (−20 to 40 °C), smoothing level (0–10), GPIO value. It also checks device state: `verify_device_exists()` asks the driver whether the device is connected; `verify_device_open_and_initialized()` calls two functions that only work on an open, initialised device.
- Invalid inputs and wrong device state raise exceptions from `easy_spec/errors/` (see [ERRORS.md](ERRORS.md)). Driver return values are generally trusted, not checked.
- `managed_spectrometer(serial)` is a context manager that opens the device and always closes it on exit. It does not initialise the device; call `initialize_spectrometer(serial)` inside the block.

### Acquisition sequence

`Spectrum.acquire_spectrum()` and `acquire_dark_spectrum()` follow the driver's required sequence:

1. Set the driver's averaging to 1.
2. Clear the "spectrum ready" flag.
3. Start the acquisition (normal or dark) with the integration time.
4. Poll the ready flag every 10 ms until it is set.
5. Read the spectrum (`array_size` points, default 2048).

With `average_count > 1`, the sequence is repeated `average_count` times and the spectra are averaged in Python. If averaging fails, a warning is printed and a single spectrum is returned instead.

Known limitations:
- The ready-flag polling has **no timeout**. If the device never reports ready, the call waits indefinitely.
- `array_size` must match the detector's pixel count; it is not read from the device automatically.
- Devices are handled one at a time; there is no hardware synchronisation between devices.

## CLI (`easy_spec/cli/`)

- `main.py`: the `easy-spec` commands, built with Typer and Rich. Each command discovers the device, opens it with `managed_spectrometer`, initialises it, acquires, exports and closes. See [CLI_USAGE.md](CLI_USAGE.md).
- `export_formats.py`: CSV, enhanced CSV, JSON and metadata sidecars, plus data checks. See [EXPORT_FORMATS.md](EXPORT_FORMATS.md).
- `wavelength_stitching.py`: resampling several devices onto one wavelength axis. See [WAVELENGTH_STITCHING_IMPLEMENTATION.md](WAVELENGTH_STITCHING_IMPLEMENTATION.md).

## Driver loading (`easy_spec/util/`)

`get_optosky_dll_path()` picks `Driver.dll` for 64-bit Python or `Driver0322_32.dll` for 32-bit Python, and looks for it in this order:

1. `OPTOSKY_DLL_PATH` (file or folder)
2. the `easy_spec` package folder
3. the current working directory
4. the system `PATH`

The driver is loaded when `easy_spec` (or `easy_spec.core`) is imported. If it is not found, the import raises `RuntimeError` with the locations it checked.

## Errors (`easy_spec/errors/`)

One module per area (connection, acquisition, calibration, temperature, trigger/GPIO). See [ERRORS.md](ERRORS.md).
