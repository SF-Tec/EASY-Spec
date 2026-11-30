# Errors and Validation

The high-level API (`easy_spec`) validates inputs before calling the driver and raises specific exceptions from `easy_spec.errors`. The `Core` layer does no validation.

The exceptions **do not share a common base class** (they all derive from `Exception`), so catch the ones you need explicitly.

## Which function raises what

| Exception | Raised when | Raised by |
|---|---|---|
| `OptoskyConfigurationError` | Invalid serial format; device not connected; device not open and initialised; array size outside 1–4096; averaging count outside 1–1000; smoothing level outside 0–10 or non-boolean processing flags | Almost every high-level function (through `verifiers.py`) |
| `SpectrometerNotFoundError` | No spectrometers connected | `discover_spectrometers()` |
| `IntegrationTimeError` | Integration time not a positive integer | `set_integration_time()`, `acquire_spectrum()`, `acquire_dark_spectrum()` |
| `SpectrumReadError` | The driver returned no data, or the wrong number of points while averaging; `average_spectra()` given no spectra or spectra of different lengths | `acquire_spectrum()`, `acquire_dark_spectrum()`, `average_spectra()` |
| `DataProcessingError` | No spectrum data passed | `process_spectrum_data()` |
| `PixelCalibrationError` | The driver reports an invalid pixel range | `get_pixel_info()` |
| `TemperatureSetError` | Target temperature not an integer in −20…40 °C | `set_ccd_temperature()` |
| `ExternalTriggerError` | Trigger integration time outside 1000–60 000 µs | `get_external_trigger_spectrum()` |
| `GPIOError` | GPIO value not an integer in 0…0xFFFFFFFF | `set_gpio_enable()` |

Defined but **not raised** by the current high-level API (reserved for future use): `SpectrometerOpenError`, `SpectrometerCloseError`, `SpectrometerInitializationError`, `SpectrumAcquisitionError`, `WavelengthCalibrationError`, `TemperatureReadError`.

`SpectrometerInitializationError` can decode the driver's initialisation error flags (thread, GAIT, RSCFS, RLCFS, RWCFS, RDCFS errors) into its message.

## What is *not* checked

- **Driver return values** are generally trusted. `open_spectrometer()` and `initialize_spectrometer()` do not check whether the driver reports success; a later call fails with `OptoskyConfigurationError` ("not open and initialized") if they did not work.
- **Integration time against device limits:** only "positive integer" is checked; the device limits are not enforced (use `get_integration_time_limits()` to read them).
- **Timeouts:** acquisition polls the ready flag with no timeout.
- `get_wavelength_range()` and `get_wavelength_resolution()` return `(0.0, 0.0)` / `0.0` instead of raising when the driver returns no wavelengths; `process_spectrum_data()` returns `[]` when the driver returns nothing.

## Device state

Most functions require the device to be **open and initialised**:

```python
from easy_spec import EasySpec, managed_spectrometer

with managed_spectrometer(serial):            # open … close
    EasySpec.initialize_spectrometer(serial)  # required
    ...
```

`verify_device_open_and_initialized()` checks this by calling two driver functions that only succeed on an open, initialised device.

## Example

```python
from easy_spec import EasySpec
from easy_spec.errors import (
    IntegrationTimeError,
    OptoskyConfigurationError,
    SpectrometerNotFoundError,
    SpectrumReadError,
)

try:
    serials = EasySpec.discover_spectrometers()
except SpectrometerNotFoundError:
    raise SystemExit("No spectrometer connected")

try:
    intensities = EasySpec.acquire_spectrum(serials[0], integration_time=10000)
except IntegrationTimeError as e:
    print(f"Invalid integration time: {e}")
except OptoskyConfigurationError as e:
    print(f"Configuration or device state problem: {e}")
except SpectrumReadError as e:
    print(f"No data from the driver: {e}")
```

## CLI exit codes

The CLI turns these errors into exit codes; see [CLI_USAGE.md](CLI_USAGE.md#exit-codes).
