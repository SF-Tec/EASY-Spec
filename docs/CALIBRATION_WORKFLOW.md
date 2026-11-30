# Calibration Workflow

This guide covers what EASY-Spec provides for calibration today: reading the wavelength calibration stored in the device, acquiring dark and white reference spectra, and the driver's own data processing.

> **Not included yet:** EASY-Spec does not combine sample, dark and white spectra into reflectance or transmittance. The references are saved as files so you can apply them in your own analysis (see [Applying the references](#applying-the-references)).

## 1. Wavelength calibration

The wavelength axis is stored in the spectrometer. EASY-Spec reads it; no calibration file is needed.

```python
from easy_spec import EasySpec, managed_spectrometer

with managed_spectrometer(serial):
    EasySpec.initialize_spectrometer(serial)
    wavelengths = EasySpec.get_wavelengths(serial)              # list of nm values
    wl_min, wl_max = EasySpec.get_wavelength_range(serial)      # (min, max) in nm
    resolution = EasySpec.get_wavelength_resolution(serial)     # average nm per pixel
```

`array_size` (default 2048) must match the detector's pixel count.

Every CLI export includes the wavelength axis read this way, and the metadata records the wavelength range and pixel count.

## 2. Dark spectrum

A dark spectrum records the detector signal with no light. Measure it with the light source **off** or the shutter **closed**, at the **same integration time** as your samples.

```powershell
easy-spec acquire-dark ATP2048L-USB -i 10000 -a 10 -s dark_10ms
```

```python
dark = EasySpec.acquire_dark_spectrum(serial, integration_time=10000, average_count=10)
```

This uses the driver's dark-acquisition function. Averaging several spectra (`-a`) reduces noise in the reference.

## 3. White reference

A white reference records the light source through the optical setup, using a white reference target (for example a diffuse reflectance standard). Use the same integration time and geometry as for the samples.

```powershell
easy-spec acquire-white ATP2048L-USB -i 10000 -a 10 -s white_10ms
```

The command checks the result:
- mean intensity below 1000 counts: signal too low (increase the integration time or check the light source);
- maximum above 60 000 counts: possible saturation (reduce the integration time).

From Python, a white reference is a normal acquisition with the target in place:

```python
white = EasySpec.acquire_spectrum(serial, integration_time=10000, average_count=10)
```

## 4. Sample

```powershell
easy-spec acquire ATP2048L-USB -i 10000 -a 10 -s sample_1
```

## Applying the references

With the three files (dark `D`, white `W`, sample `S`, same integration time and pixel count), the usual relative reflectance or transmittance is:

```
R = (S − D) / (W − D)
```

For example with NumPy:

```python
import numpy as np

S, D, W = np.array(sample), np.array(dark), np.array(white)
denominator = W - D
R = np.divide(S - D, denominator, out=np.full_like(S, np.nan), where=denominator > 0)
```

Pixels where `W − D` is zero or negative are set to NaN.

## Driver-side processing

`Calibration.process_spectrum_data()` passes a spectrum to the driver's own processing function:

```python
processed = EasySpec.process_spectrum_data(
    intensities,
    smooth_level=2,            # 0–10
    deduct_dark=True,          # driver's dark deduction
    nonlinear_correct=True,    # driver's nonlinearity correction
    shape_calibration=False,   # driver's shape calibration
)
```

What each correction does is defined by the Optosky driver; see the vendor documentation. If the driver returns nothing, the function returns an empty list.

## Recording what was done

The exported metadata currently always records `dark_corrected: false` and `calibration_applied: false`, because the CLI exports raw spectra. If you apply corrections in your own analysis, record them there.
