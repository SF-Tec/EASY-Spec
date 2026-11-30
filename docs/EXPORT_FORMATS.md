# Export Formats

The `easy-spec` CLI writes spectra as CSV, as JSON, or both (`--format csv|json|both`). Wavelengths are in nm with 2 decimals; intensities are raw detector counts. The CLI does not apply dark or white correction.

## File names

| File | Name |
|---|---|
| Spectrum | `YYYYMMDD_HHMMSS_<sample>_<serial>.csv` / `.json`, or the `--output` path with its extension replaced |
| CSV sidecar | `<csv file name>.meta.json` (for example `…_sample_1_ATP2048L.csv.meta.json`) |
| Combined (multi-device) | `YYYYMMDD_HHMMSS_<sample>_combined.csv` / `.json` (+ `.csv.meta.json`) |

## CSV

```csv
Wavelength(nm),Intensity(counts)
200.00,1523
200.44,1531
```

One row per pixel. Opens directly in spreadsheet software and in tools such as Python (pandas), R or MATLAB.

### Enhanced CSV (`--enhanced-csv`)

The same table, preceded by metadata as `#` comment lines. No sidecar is written in this mode.

```csv
# EASY-Spec Spectrum Export
# Device: ATP2048L-USB
# Product: ATP2048L
# Timestamp: 2026-11-30T14:25:41.772000
# Integration Time: 10000 μs
# Averaging: 5
# Sample ID: sample_1
# CCD Temperature: -5.0 °C
# EASY-Spec Version: 1.0.0
#
Wavelength(nm),Intensity(counts)
200.00,1523
```

The `Product` and `CCD Temperature` lines appear only when that information is available. To read it with pandas: `pd.read_csv(path, comment="#")`.

### Metadata sidecar (default for CSV)

Written next to the CSV unless `--no-metadata` or `--enhanced-csv` is used.

```json
{
  "export_info": {
    "timestamp": "2026-11-30T14:25:41.772000",
    "easy_spec_version": "1.0.0",
    "cli_version": "1.0.0",
    "csv_file": "20261130_142541_sample_1_ATP2048L-USB.csv"
  },
  "devices": [
    {
      "device_serial": "ATP2048L-USB",
      "product_name": "ATP2048L",
      "integration_time": 10000,
      "averaging": 5,
      "ccd_temperature": -5.0,
      "wavelength_range": [200.0, 1100.0],
      "pixel_count": 2048
    }
  ],
  "sample_info": { "sample_id": "sample_1", "notes": null },
  "acquisition_parameters": {
    "dark_corrected": false,
    "calibration_applied": false,
    "smoothing_level": null
  }
}
```

`integration_time` is in µs; `ccd_temperature` is in °C, or `null` when the device does not report it (it is not recorded by `multi-acquire`).

## JSON

One file with metadata and data:

```json
{
  "metadata": {
    "export_timestamp": "2026-11-30T14:25:41.772000",
    "easy_spec_version": "1.0.0",
    "cli_version": "1.0.0",
    "format_version": "1.0"
  },
  "device": {
    "serial": "ATP2048L-USB",
    "product_name": "ATP2048L",
    "integration_time_us": 10000,
    "averaging": 5,
    "ccd_temperature_c": -5.0,
    "wavelength_range_nm": [200.0, 1100.0],
    "pixel_count": 2048,
    "attributes": 1,
    "integration_time_limits_us": [10, 10000000]
  },
  "sample": { "sample_id": "sample_1", "notes": null },
  "acquisition": { "dark_corrected": false, "calibration_applied": false, "smoothing_level": null },
  "spectrum": {
    "wavelengths_nm": [200.0, 200.44],
    "intensities_counts": [1523.0, 1531.0]
  }
}
```

`attributes` and `integration_time_limits_us` are included when the device reports them.

`export_spectrum_json_compact()` (Python only, not used by the CLI) writes just `{"device", "wavelengths", "intensities"}` without indentation.

## Combined multi-device files

**CSV:** one wavelength column and one intensity column per device. Empty cells mean the wavelength is outside that device's range.

```csv
Wavelength(nm),UVVIS0001_Intensity(counts),NIR000002_Intensity(counts)
300.00,30000,
…
875.00,30000,30000
…
1299.80,,30000
```

**Sidecar** (`.csv.meta.json`): the same structure as the single-device sidecar, with one entry per device in `devices`, `export_type: "multi_device_stitched"`, and a `wavelength_stitching` section:

```json
"wavelength_stitching": {
  "mode": "stitch",
  "wavelength_spacing_nm": null,
  "unified_range_nm": [300.0, 1300.0],
  "grid_points": 3412,
  "overlaps": [{"device1": "UVVIS0001", "device2": "NIR000002", "range": [850.0, 900.0], "size": 50.0}],
  "gaps": [],
  "note": "NaN values in CSV indicate wavelengths outside a device's range"
}
```

`wavelength_spacing_nm` is `null` when the spacing was chosen automatically.

**JSON:** `metadata`, `sample`, a `stitching` section (same fields as above), and `devices`, where each device has its original range and pixel count plus `stitched_spectrum` (`wavelengths_nm`, `intensities_counts`, with `null` outside the device's range).

See [WAVELENGTH_STITCHING_IMPLEMENTATION.md](WAVELENGTH_STITCHING_IMPLEMENTATION.md) for how the common axis is built.

## Data checks

Before exporting a single-device spectrum, the CLI checks that:
- wavelengths and intensities have the same length;
- there are no NaN or infinite values;
- wavelengths are strictly increasing;
- intensities are within 0–65535 (16-bit range).

A failed check prints a **warning** and is logged; the file is still written.
