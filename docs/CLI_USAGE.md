# EASY-Spec CLI Usage Guide

Command-line tool for Optosky spectrometers: device discovery, acquisition (sample, dark and white reference), sequential multi-device acquisition, and export to CSV/JSON.

**Command:** `easy-spec`

## Installation

```powershell
pip install .              # from a clone of the repository
pip install -e ".[dev]"    # development install
```

The Optosky driver (`Driver.dll`) must be available; see the main [README](../README.md#-optosky-driver-required-not-included).

Run `easy-spec --help` or `easy-spec <command> --help` for the full list of options.

## Commands

| Command | Purpose |
|---|---|
| `list-devices` | List connected spectrometers |
| `device-info <serial>` | Show product name, attributes, integration-time range and pixel count |
| `test-device <serial>` | Check discovery, connection, initialisation and information retrieval |
| `acquire <serial>` | Acquire a spectrum and export it |
| `acquire-dark <serial>` | Acquire a dark spectrum and export it |
| `acquire-white <serial>` | Acquire a white reference and export it |
| `multi-acquire` | Acquire from several devices, one after another, optionally into one combined file |

All integration times are in **microseconds** (10 000 µs = 10 ms).

## Quick start

```powershell
easy-spec list-devices
easy-spec device-info ATP2048L-USB
easy-spec test-device ATP2048L-USB
easy-spec acquire ATP2048L-USB -i 10000 -s water_1
```

`list-devices` output:

```
Found 2 Optosky spectrometer(s):
  - ATP2048L-USB
  - ATP2048S-001
```

`test-device` output:

```
Testing device: ATP2048L-USB

OK Device Discovery: Found
OK Device Connection: Success
OK Device Initialization: Success
OK Device Information: Retrieved

Device ATP2048L-USB passed all basic health checks!
```

## Single-device acquisition

`acquire`, `acquire-dark` and `acquire-white` share the same options:

| Option | Default | Description |
|---|---|---|
| `--integration-time`, `-i` | `10000` | Integration time in µs |
| `--average-count`, `-a` | `1` | Number of spectra to average (software average of consecutive acquisitions) |
| `--sample`, `-s` | `sample` / `dark` / `white_ref` | Sample name used in the file name and metadata |
| `--output`, `-o` | auto | Output path (its folder must exist). The extension is replaced by `.csv` / `.json` as needed |
| `--format`, `-f` | `csv` | `csv`, `json` or `both` |
| `--metadata` / `--no-metadata` | on | Write a `.meta.json` sidecar next to the CSV |
| `--enhanced-csv` | off | Write the metadata as `#` comment lines at the top of the CSV instead of a sidecar |

Each command opens and initialises the device, sets the integration time, acquires, reads the wavelength calibration from the device, checks the data (see [EXPORT_FORMATS.md](EXPORT_FORMATS.md#data-checks)), reads the CCD temperature when the device supports it, exports the files, and closes the device.

```powershell
easy-spec acquire ATP2048L-USB -i 50000 -a 5 -s sample_1            # CSV + sidecar
easy-spec acquire ATP2048L-USB -i 50000 -f json -s sample_1         # JSON only
easy-spec acquire ATP2048L-USB -i 50000 -f both -s sample_1         # CSV + sidecar + JSON
easy-spec acquire ATP2048L-USB -i 50000 --enhanced-csv -s sample_1  # CSV with metadata header
easy-spec acquire ATP2048L-USB -o results/run3.csv                   # chosen file name
```

**Dark spectrum:** `acquire-dark` uses the driver's dark-acquisition function. It reminds you to switch the light source off or close the shutter before measuring.

**White reference:** `acquire-white` takes a normal acquisition with a white reference target in place (for example a diffuse reflectance standard). It warns when the mean intensity is below 1000 counts (signal too low) or the maximum is above 60 000 counts (possible saturation), and prints the mean, maximum and minimum.

Both references are saved as files. The CLI does not apply them to sample spectra; see [CALIBRATION_WORKFLOW.md](CALIBRATION_WORKFLOW.md).

**File names:** `YYYYMMDD_HHMMSS_<sample>_<serial>.csv` / `.json`, plus `<file>.csv.meta.json` for the sidecar. Files are written to the current directory unless `--output` is given.

## Multi-device acquisition

```powershell
easy-spec multi-acquire -i 10000 -s sample_1                                  # all connected devices
easy-spec multi-acquire -i 10000 -d "ATP2048L-USB,ATP2048S-001" -s sample_1   # chosen devices
easy-spec multi-acquire -i 10000 -s sample_1 --combined                       # plus one combined file
easy-spec multi-acquire -i 10000 -s sample_1 -c --wavelength-spacing 0.5 -o results
```

| Option | Default | Description |
|---|---|---|
| `--devices`, `-d` | all | Comma-separated serials. Serials that are not connected are reported and skipped |
| `--integration-time`, `-i` | `10000` | Integration time in µs (same for every device) |
| `--average-count`, `-a` | `1` | Spectra to average per device |
| `--sample`, `-s` | `sample` | Sample name |
| `--output-dir`, `-o` | current directory | Output folder (created if needed) |
| `--format`, `-f` | `csv` | `csv`, `json` or `both` |
| `--metadata` / `--no-metadata` | on | Sidecar files |
| `--combined`, `-c` | off | Also write one combined file with all devices |
| `--combine-mode` | `stitch` | `stitch`, `interpolate` or `as-is` (see below) |
| `--wavelength-spacing` | auto | Grid spacing in nm for the combined file |

Devices are measured **one after another**, not simultaneously. Each device gets its own files. If one device fails, the others continue and the command ends with exit code `2`.

With `--combined`, the spectra are put on a common wavelength axis:

- `stitch` (default) and `interpolate`: every device is linearly resampled onto one uniform grid covering all devices. The spacing is the finest device spacing, or `--wavelength-spacing`. Wavelengths outside a device's range are left empty. In the current version both modes give the same result.
- `as-is`: no resampling. Only valid when all devices have the same number of pixels and wavelengths within 0.5 nm; otherwise the command falls back to `stitch` with a warning.

Details: [MULTI_ACQUIRE_IMPLEMENTATION.md](MULTI_ACQUIRE_IMPLEMENTATION.md) and [WAVELENGTH_STITCHING_IMPLEMENTATION.md](WAVELENGTH_STITCHING_IMPLEMENTATION.md). File formats: [EXPORT_FORMATS.md](EXPORT_FORMATS.md).

## Exit codes

| Code | Meaning |
|---|---|
| `0` | Success |
| `1` | No devices found, device not found, or invalid configuration |
| `2` | `test-device`: a check failed. `multi-acquire`: at least one device failed |
| `3` | Invalid option value (`--format`, `--combine-mode`, `--wavelength-spacing`) |
| `4` | Unexpected error (see the log) |

## Logging

Every command logs to the console and to `easy-spec.log` in the **current directory**. Check this file when something fails.

## Scripting

Use the exit code to check the result:

```powershell
easy-spec list-devices
if ($LASTEXITCODE -ne 0) { Write-Host "No devices available"; exit 1 }

$devices = easy-spec list-devices | Select-String -Pattern "^  - " | ForEach-Object { $_.Line.Trim().TrimStart("- ") }
foreach ($device in $devices) {
    easy-spec test-device $device
    easy-spec acquire $device -i 50000 -s "experiment_1"
}
```

## Troubleshooting

See [TROUBLESHOOTING.md](TROUBLESHOOTING.md).
