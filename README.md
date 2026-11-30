# EASY-Spec: Efficient Acquisition SYstem for Spectroscopy

> **Disclaimer:** EASY-Spec (Python package `easy-spec`, imported as `easy_spec`) is an independent project developed by Survey And Foresee Technologies S.L. It is not affiliated with, endorsed by, or sponsored by Optosky. "Optosky" is a trademark of its respective owner.

EASY-Spec is a software project that integrates Optosky spectrometers into a single, validated interface for spectroscopy acquisition, configuration and data handling. The code is published as the Python package `easy-spec` (imported as `easy_spec`), which provides low-level DLL access, a high-level API with parameter validation and error handling, and the `easy-spec` command-line tool.

## Project scope

The project was planned in four work packages:

- **T1, Device integration:** unified abstraction layer, synchronisation between devices, and data export.
- **T2, Configurability:** automatic device detection and configuration, calibration protocols, real-time diagnostics and data management.
- **T3, Validation:** pilot system in a real food-analysis environment, plus performance, accuracy and integration tests.
- **T4, Documentation:** technical documentation, user guides and use cases.

## Funding and legal framework

EASY-Spec was funded under the Canary Islands programme for the promotion of disruptive innovation projects:

- **Bases reguladoras:** Orden 139/2023 (Boletín Oficial de Canarias n.º 106, 2 June 2023), which regulates grants for the promotion of disruptive innovation projects in the Canary Islands.
- **Call for 2025:** Orden 454/2024 (Boletín Oficial de Canarias n.º 245, 10 December 2024).
- **Grant award:** Orden 144/2025, of 6 March 2025, granted to Survey and Foresee Technologies S.L. Laboral for the project "EASY-Spec: Efficient Acquisition SYstem for Spectroscopy" (file IProIC2025010043).
- **General framework:** Ley 38/2003, General de Subvenciones; Decreto 36/2009, régimen general de subvenciones de la Comunidad Autónoma de Canarias.

This project is co-financed by the Canary Islands Government through the Agencia Canaria de Investigación, Innovación y Sociedad de la Información, and by the European Regional Development Fund (ERDF).

## 📁 Architecture

```
easy-spec CLI (easy_spec/cli/)      ← Command-line tool for lab users
    ↓
High-level API (easy_spec/)         ← Validated functions with clear errors
    ↓
Core functions (easy_spec/core/)    ← 1:1 wrappers of the driver functions
    ↓
CFFI interface                      ← Calls into Driver.dll
    ↓
Optosky Driver.dll                  ← Hardware interface (not included)
```

| Folder | Contents |
|---|---|
| `easy_spec/` | High-level API: `EasySpec`, `Spectrometer`, `Spectrum`, `Calibration`, `Advanced`, `managed_spectrometer` |
| `easy_spec/core/` | Raw driver wrappers (`Core`), organised by domain. Mapping to the C API: [docs/CORE_MAPPING.md](docs/CORE_MAPPING.md) |
| `easy_spec/cli/` | `easy-spec` command-line tool, export formats and wavelength stitching. Guide: [docs/CLI_USAGE.md](docs/CLI_USAGE.md) |
| `easy_spec/errors/` | Exception hierarchy |
| `easy_spec/util/` | Driver (DLL) location helper |
| `tests/` | Unit tests, hardware tests and manual scripts. See [tests/README.md](tests/README.md) |

## 📚 Documentation

| Document | Contents |
|---|---|
| [docs/CLI_USAGE.md](docs/CLI_USAGE.md) | All `easy-spec` commands, options and exit codes |
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | Layers, acquisition sequence, driver loading, known limitations |
| [docs/CALIBRATION_WORKFLOW.md](docs/CALIBRATION_WORKFLOW.md) | Wavelength calibration, dark and white references |
| [docs/MULTI_ACQUIRE_IMPLEMENTATION.md](docs/MULTI_ACQUIRE_IMPLEMENTATION.md) | Sequential multi-device acquisition |
| [docs/WAVELENGTH_STITCHING_IMPLEMENTATION.md](docs/WAVELENGTH_STITCHING_IMPLEMENTATION.md) | Combining devices on one wavelength axis |
| [docs/EXPORT_FORMATS.md](docs/EXPORT_FORMATS.md) | CSV, JSON and metadata file formats |
| [docs/ERRORS.md](docs/ERRORS.md) | Exceptions and input validation |
| [docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md) | Common problems and fixes |
| [docs/CORE_MAPPING.md](docs/CORE_MAPPING.md) | Driver C functions and their Python wrappers |

## 📋 Requirements

- **Python 3.10+**, matching the bitness of the driver (64-bit Python for `Driver.dll`, 32-bit for `Driver0322_32.dll`)
- **Windows** (the Optosky driver is a Windows DLL)
- **An Optosky spectrometer** and the Optosky driver (see below)
- Python dependencies are installed automatically: `cffi`, `numpy`, `matplotlib`, `scipy`, `typer`, `rich`

## 🔌 Optosky Driver (required, not included)

This repository does **not** ship the Optosky driver. Obtain `Driver.dll` (64-bit Python) or `Driver0322_32.dll` (32-bit Python) from Optosky (it is supplied with the spectrometer SDK). If the SDK includes other DLLs that the driver depends on, keep them in the same folder as the driver.

EASY-Spec looks for the driver in these locations, in order:

1. The `OPTOSKY_DLL_PATH` environment variable (path to the DLL file or its folder)
2. The installed `easy_spec` package folder
3. The current working directory
4. A folder on the system `PATH`

The driver is proprietary software of Optosky and is subject to Optosky's own license terms.

> The driver is loaded when `easy_spec` is imported, so `import easy_spec` fails with a `RuntimeError` if the driver can't be found.

## 🚦 Installation

```bash
git clone https://github.com/SF-Tec/EASY-Spec.git
cd EASY-Spec

# Regular install
pip install .

# Or, for development (editable, with test and lint tools)
pip install -e ".[dev]"
```

This installs the `easy_spec` package and the `easy-spec` command.

## 🖥️ Command-line tool

```powershell
easy-spec list-devices                              # Find connected spectrometers
easy-spec device-info <serial>                      # Model, serial, manufacturer, version...
easy-spec test-device <serial>                      # Basic connection and initialisation check
easy-spec acquire <serial> -i 10000 -s sample_1     # Acquire a spectrum (integration time in µs) and export it
easy-spec acquire-dark <serial> -i 10000            # Dark reference
easy-spec acquire-white <serial> -i 10000           # White reference
easy-spec multi-acquire --devices <s1>,<s2> --combined   # Sequential multi-device acquisition, optionally stitched
```

Exports are CSV (optionally with a metadata header) or JSON with a metadata sidecar. Full guide: [docs/CLI_USAGE.md](docs/CLI_USAGE.md). Run `easy-spec <command> --help` for every option.

## 🚀 Python quick start

All high-level functions are static methods that take the device **serial number**. `EasySpec` combines all of them in one class; you can also use `Spectrometer`, `Spectrum`, `Calibration` and `Advanced` separately.

```python
from easy_spec import EasySpec, managed_spectrometer

serials = EasySpec.discover_spectrometers()
serial = serials[0]

with managed_spectrometer(serial):          # opens the device, closes it on exit
    EasySpec.initialize_spectrometer(serial)

    info = EasySpec.quick_device_info(serial)
    print(info)

    # Integration time is in microseconds (10000 µs = 10 ms)
    intensities = EasySpec.acquire_spectrum(serial, integration_time=10000, average_count=5)
    wavelengths = EasySpec.get_wavelengths(serial)

    print(f"{len(intensities)} points, {wavelengths[0]:.1f}–{wavelengths[-1]:.1f} nm")
```

`array_size` (default `2048`) must match the detector's pixel count; pass it to `acquire_spectrum` and `get_wavelengths` for detectors with a different size.

### Main functions

| Area | Functions |
|---|---|
| Devices (`Spectrometer`) | `discover_spectrometers()`, `open_spectrometer(serial)`, `initialize_spectrometer(serial)`, `close_spectrometer(serial)`, `get_device_info(serial)`, `quick_device_info(serial)`, `quick_device_info_full(serial)` |
| Acquisition (`Spectrum`) | `set_integration_time(serial, us)`, `get_integration_time(serial)`, `get_integration_time_limits(serial)`, `acquire_spectrum(serial, integration_time, array_size=2048, average_count=1)`, `acquire_dark_spectrum(...)`, `average_spectra(spectra)` |
| Calibration (`Calibration`) | `get_wavelengths(serial)`, `get_wavelength_range(serial)`, `get_wavelength_resolution(serial)`, `process_spectrum_data(data, smooth_level, deduct_dark, nonlinear_correct, shape_calibration)`, `get_pixel_info()`, `quick_spectrum(serial, integration_time)` |
| Advanced (`Advanced`) | `get_ccd_temperature(serial)`, `set_ccd_temperature(serial, °C)`, `get_external_trigger_spectrum(serial, integration_time)`, `stop_external_trigger(serial)`, `set_gpio_enable(serial, data)` |
| Context manager | `managed_spectrometer(serial)` |

## 🛡️ Error handling

Inputs are validated before they reach the driver, and problems are raised as specific exceptions:

```python
from easy_spec import EasySpec
from easy_spec.errors import (
    IntegrationTimeError,
    OptoskyConfigurationError,
    SpectrometerNotFoundError,
    SpectrumReadError,
)

try:
    intensities = EasySpec.acquire_spectrum(serial, integration_time=10000)
except IntegrationTimeError as e:          # invalid integration time
    print(e)
except OptoskyConfigurationError as e:     # invalid input, device not found, or not open/initialised
    print(e)
except SpectrumReadError as e:             # the driver returned no data
    print(e)
```

The exceptions do not share a common base class, so catch the ones you need explicitly. See [docs/ERRORS.md](docs/ERRORS.md) for which function raises what.

## 🏗️ Direct driver access

For advanced users, `Core` exposes the driver functions one-to-one, without validation (see [docs/CORE_MAPPING.md](docs/CORE_MAPPING.md)):

```python
from easy_spec.core import Core

serials = Core.find_all_spectrometers()
Core.open_spectrometer_by_serial(serial)
Core.initialize_by_serial(serial)

Core.clear_spectrum_ready_flag_by_serial(serial)
Core.get_spectrum_by_serial(serial, 10000)              # start acquisition (µs)
while not Core.get_spectrum_ready_flag_by_serial(serial):
    pass
data = Core.read_spectrum_by_serial(serial, 2048)

Core.close_spectrometer_by_serial(serial)
```

## 🧪 Testing

```bash
# Unit tests (need the driver, but no spectrometer)
python -m pytest tests/unit

# Hardware tests (need a connected spectrometer)
python -m pytest tests/integration/device

# Test runner with a summary report
python tests/run_all_tests.py
```

See [tests/README.md](tests/README.md) for details.

## 🤝 Contributing

1. Keep the layered structure: `core` wraps the driver 1:1; validation and convenience live in the high-level API.
2. Validate all parameters and raise the specific exceptions from `easy_spec.errors`.
3. Add tests for new functionality.
4. Update the documentation.

## 📄 License

Copyright 2026 Survey And Foresee Technologies S.L.

Licensed under the [Business Source License 1.1](LICENSE) (BSL 1.1). See [NOTICE](NOTICE) for attribution notices.

- **Allowed without a commercial license:** copying, modifying, creating derivative works, redistributing, and non-production use (development, testing, research and evaluation).
- **Production use** requires a commercial license from Survey And Foresee Technologies S.L. Contact: [info@sftec.es](mailto:info@sftec.es).
- **Change Date:** on 2030-12-01, or four years after a version is first published under the BSL (whichever comes first), that version becomes available under the [Apache License, Version 2.0](https://www.apache.org/licenses/LICENSE-2.0).

BSL 1.1 is a source-available license, not an OSI-approved open source license.

This license covers the EASY-Spec source code only. It does not cover the Optosky driver, which is not distributed with this project.

## 🙏 Acknowledgments

- Developed with support from the Canary Islands Government grant programme for disruptive innovation projects, co-financed by the ERDF (see *Funding and legal framework*).
- Architecture inspired by **Pyvium**, an earlier integration project by Survey And Foresee Technologies.
- Built on top of the **Optosky Driver.dll** API (driver not included).
- Uses **CFFI** for C library integration.
