# Wavelength Stitching

When several spectrometers measure the same sample, their wavelength axes differ: different ranges (for example UV-VIS and NIR), different numbers of pixels, and slightly different calibrations. `easy_spec/cli/wavelength_stitching.py` puts them on one common axis so they can be stored in a single table.

It is used by `easy-spec multi-acquire --combined` (see [MULTI_ACQUIRE_IMPLEMENTATION.md](MULTI_ACQUIRE_IMPLEMENTATION.md)).

## Combine modes

| `--combine-mode` | What happens |
|---|---|
| `stitch` (default) | Resample every device onto one uniform grid covering all devices |
| `interpolate` | Currently identical to `stitch` |
| `as-is` | Keep the first device's wavelengths and do not resample. Allowed only if all devices are compatible (below); otherwise falls back to `stitch` with a warning |

## Grid (`determine_wavelength_grid`)

1. Global range: from the lowest to the highest wavelength of all devices.
2. Spacing: `--wavelength-spacing` if given; otherwise, for each device, the median distance between consecutive wavelengths, and the smallest of those values (the finest device).
3. Grid: uniform points from the global minimum to the global maximum with that spacing.

Each device needs at least 2 wavelength points.

## Resampling (`interpolate_to_common_grid`)

Each device's spectrum is resampled onto the grid with **linear interpolation** (`scipy.interpolate.interp1d`). Grid points outside a device's own range get **NaN**: nothing is extrapolated.

The input wavelengths must be strictly increasing and the same length as the intensities; otherwise `ValueError` is raised.

## Overlaps and gaps

Where two devices overlap, **both values are kept**, each in its own column. The overlapping region is **not averaged or blended**. Where no device covers a range (a gap), all columns are empty.

`get_wavelength_coverage_info` reports, and the combined metadata records:
- `unified_range_nm`: global (min, max);
- `grid_points`: number of points in the combined file;
- `overlaps`: each pair of devices that overlap, with the overlapping range and size;
- `gaps`: ranges not covered by any device.

## `as-is` compatibility (`validate_wavelength_compatibility`)

All devices must have:
- the same number of pixels as the first device, and
- every wavelength within **0.5 nm** of the first device's wavelength at the same pixel.

## Example

Two devices, 300–900 nm (2048 pixels) and 850–1300 nm (512 pixels), with automatic spacing:

- spacing ≈ 0.29 nm (from the 2048-pixel device), so about 3400 grid points from 300 to 1300 nm;
- CSV columns `Wavelength(nm), <serial1>_Intensity(counts), <serial2>_Intensity(counts)`;
- first device's column empty above 900 nm; second device's column empty below 850 nm;
- 850–900 nm: both columns filled (overlap reported in the metadata).

With `--wavelength-spacing 1.0` the same data gives 1001 points (300, 301, …, 1300 nm).

## Using it from Python

```python
import numpy as np
from easy_spec.cli.wavelength_stitching import interpolate_full_grid, get_wavelength_coverage_info

spectra = [
    {"serial": "UVVIS", "wavelengths": np.array(wl1), "intensities": np.array(i1)},
    {"serial": "NIR",   "wavelengths": np.array(wl2), "intensities": np.array(i2)},
]
grid, per_device = interpolate_full_grid(spectra, wavelength_spacing=1.0)   # None = automatic
coverage = get_wavelength_coverage_info(spectra)
```

The arrays must be NumPy arrays. `per_device[serial]` contains NaN outside that device's range.
