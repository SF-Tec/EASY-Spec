"""
Wavelength range stitching for multi-device spectrum combination.

Handles scenarios where different spectrometers have different wavelength ranges,
enabling combined exports that span the full range of all devices.

Examples:
    - UV-VIS (300-900nm) + NIR (900-1300nm) → Combined (300-1300nm)
    - Overlapping ranges with intelligent blending
    - Different pixel resolutions with interpolation
"""

from typing import Any, Dict, List, Optional, Tuple

import numpy as np
from scipy.interpolate import interp1d


def stitch_wavelengths(
    device_spectra: List[Dict[str, Any]]
) -> Tuple[np.ndarray, Dict[str, np.ndarray]]:
    """
    Stitch multiple device spectra into unified wavelength range.

    Combines spectra from devices with different wavelength ranges into a single
    unified spectrum. Uses interpolation to resample all devices onto a common
    wavelength grid. Out-of-range values are set to NaN.

    Args:
        device_spectra: List of dicts with keys:
            - serial: Device serial number (str)
            - wavelengths: Wavelength array (np.ndarray)
            - intensities: Intensity array (np.ndarray)

    Returns:
        Tuple of:
            - unified_wavelengths: Combined wavelength array covering full range
            - device_intensities: Dict mapping serial -> interpolated intensities
                                 (NaN for wavelengths outside device range)

    Algorithm:
        1. Find global wavelength range (min, max) across all devices
        2. Determine optimal grid spacing (use finest device resolution)
        3. Create unified wavelength grid
        4. Interpolate each device onto unified grid
        5. Mark out-of-range values as NaN

    Example:
        >>> device_spectra = [
        ...     {'serial': 'UV-VIS', 'wavelengths': np.array([300, 400, 500]),
        ...      'intensities': np.array([100, 200, 300])},
        ...     {'serial': 'NIR', 'wavelengths': np.array([500, 600, 700]),
        ...      'intensities': np.array([400, 500, 600])}
        ... ]
        >>> wl, intensities = stitch_wavelengths(device_spectra)
        >>> wl  # Combined range 300-700nm
        >>> intensities['UV-VIS']  # 100, 200, 300, NaN, NaN, NaN, NaN
        >>> intensities['NIR']     # NaN, NaN, NaN, 400, 500, 600
    """
    if not device_spectra:
        raise ValueError("device_spectra list is empty")

    if len(device_spectra) == 1:
        # Single device - no stitching needed
        spec = device_spectra[0]
        return spec['wavelengths'].copy(), {spec['serial']: spec['intensities'].copy()}

    # Determine optimal unified wavelength grid
    unified_grid = determine_wavelength_grid(device_spectra, spacing=None)

    # Interpolate each device onto unified grid
    unified_spectra = {}
    for spec in device_spectra:
        serial = spec['serial']
        interpolated = interpolate_to_common_grid(
            spec['wavelengths'],
            spec['intensities'],
            unified_grid,
            fill_value=np.nan
        )
        unified_spectra[serial] = interpolated

    return unified_grid, unified_spectra


def interpolate_to_common_grid(
    wavelengths_in: np.ndarray,
    intensities_in: np.ndarray,
    wavelengths_out: np.ndarray,
    fill_value: float = np.nan,
    kind: str = 'linear'
) -> np.ndarray:
    """
    Interpolate spectrum onto new wavelength grid.

    Uses linear interpolation within the input wavelength range.
    Values outside the input range are filled with fill_value (default: NaN).

    Args:
        wavelengths_in: Original wavelength array
        intensities_in: Original intensity array
        wavelengths_out: Target wavelength grid
        fill_value: Value for out-of-range wavelengths (default: NaN)
        kind: Interpolation method ('linear', 'cubic', etc.)

    Returns:
        Interpolated intensity array on wavelengths_out grid

    Raises:
        ValueError: If input arrays have different lengths
        ValueError: If wavelengths are not monotonically increasing

    Example:
        >>> wl_in = np.array([300, 400, 500])
        >>> int_in = np.array([100, 200, 300])
        >>> wl_out = np.array([250, 300, 350, 400, 450, 500, 550])
        >>> interpolate_to_common_grid(wl_in, int_in, wl_out)
        array([nan, 100., 150., 200., 250., 300., nan])
    """
    # Validation
    if len(wavelengths_in) != len(intensities_in):
        raise ValueError(
            f"Wavelength and intensity arrays must have same length: "
            f"{len(wavelengths_in)} vs {len(intensities_in)}"
        )

    if len(wavelengths_in) < 2:
        raise ValueError("Need at least 2 points for interpolation")

    # Check monotonicity
    if not np.all(np.diff(wavelengths_in) > 0):
        raise ValueError("Wavelengths must be monotonically increasing")

    # Create interpolator
    # bounds_error=False allows extrapolation beyond range
    # fill_value sets the extrapolation value
    f = interp1d(
        wavelengths_in,
        intensities_in,
        kind=kind,
        bounds_error=False,
        fill_value=fill_value,
        assume_sorted=True  # Optimization since we validated monotonicity
    )

    # Interpolate
    return f(wavelengths_out)


def determine_wavelength_grid(
    device_spectra: List[Dict[str, Any]],
    spacing: Optional[float] = None
) -> np.ndarray:
    """
    Determine optimal unified wavelength grid for multi-device stitching.

    Finds the global wavelength range across all devices and creates a uniform
    grid. Grid spacing is either specified manually or auto-detected as the
    finest resolution among all devices.

    Args:
        device_spectra: List of device spectra dicts with 'wavelengths' key
        spacing: Manual grid spacing in nm (auto-detect if None)

    Returns:
        Unified wavelength array with uniform spacing

    Raises:
        ValueError: If device_spectra is empty
        ValueError: If any device has < 2 wavelength points

    Algorithm:
        1. Collect all wavelengths from all devices
        2. Find global min and max wavelengths
        3. Determine spacing:
           - If specified: use manual spacing
           - If auto: use median spacing of finest-resolution device
        4. Create grid from min to max with determined spacing

    Example:
        >>> device_spectra = [
        ...     {'wavelengths': np.array([300, 302, 304])},  # 2nm spacing
        ...     {'wavelengths': np.array([500, 501, 502])}   # 1nm spacing
        ... ]
        >>> determine_wavelength_grid(device_spectra)  # Uses 1nm spacing (finer)
        array([300., 301., 302., ..., 501., 502.])
    """
    if not device_spectra:
        raise ValueError("device_spectra list is empty")

    # Collect all wavelengths to find global range
    all_wavelengths = []
    for spec in device_spectra:
        wl = spec['wavelengths']
        if len(wl) < 2:
            raise ValueError(
                f"Device {spec.get('serial', 'unknown')} has < 2 wavelength points"
            )
        all_wavelengths.append(wl)

    # Find global range
    wl_min = min(wl.min() for wl in all_wavelengths)
    wl_max = max(wl.max() for wl in all_wavelengths)

    # Determine grid spacing
    if spacing is None:
        # Auto-detect: use finest resolution among devices
        spacings = []
        for wl in all_wavelengths:
            # Use median spacing to be robust against outliers
            device_spacing = np.median(np.diff(wl))
            spacings.append(device_spacing)

        spacing = min(spacings)  # Use finest resolution

    # Create uniform grid
    # Add small epsilon to ensure max is included
    epsilon = spacing * 0.01
    grid = np.arange(wl_min, wl_max + epsilon, spacing)

    return grid


def validate_wavelength_compatibility(
    device_spectra: List[Dict[str, Any]],
    tolerance: float = 0.5  # nm
) -> Tuple[bool, Optional[str]]:
    """
    Check if device wavelength ranges are compatible for as-is mode.

    Validates that all devices have:
    - Same number of wavelength points
    - Same wavelength range (within tolerance)
    - Aligned wavelengths (within tolerance)

    This is required for the "as-is" combine mode where no interpolation
    is performed and devices are assumed to have identical wavelength grids.

    Args:
        device_spectra: List of device spectra dicts
        tolerance: Maximum allowed wavelength deviation in nm

    Returns:
        Tuple of:
            - is_compatible: True if all devices compatible
            - error_message: Description of incompatibility (None if compatible)

    Example:
        >>> device_spectra = [
        ...     {'serial': 'Dev1', 'wavelengths': np.array([200, 300, 400])},
        ...     {'serial': 'Dev2', 'wavelengths': np.array([200, 300, 400])}
        ... ]
        >>> validate_wavelength_compatibility(device_spectra)
        (True, None)

        >>> device_spectra = [
        ...     {'serial': 'Dev1', 'wavelengths': np.array([200, 300, 400])},
        ...     {'serial': 'Dev2', 'wavelengths': np.array([300, 400, 500])}
        ... ]
        >>> validate_wavelength_compatibility(device_spectra)
        (False, "Device Dev2 has range [300.0, 500.0] vs reference [200.0, 400.0]")
    """
    if not device_spectra:
        return True, None

    if len(device_spectra) == 1:
        return True, None

    # Use first device as reference
    ref_spec = device_spectra[0]
    ref_wl = ref_spec['wavelengths']
    ref_serial = ref_spec.get('serial', 'reference')

    for spec in device_spectra[1:]:
        serial = spec.get('serial', 'unknown')
        wl = spec['wavelengths']

        # Check length
        if len(wl) != len(ref_wl):
            return False, (
                f"Device {serial} has {len(wl)} pixels vs "
                f"{ref_serial} with {len(ref_wl)} pixels"
            )

        # Check wavelength range (first and last points)
        range_deviation_start = abs(wl[0] - ref_wl[0])
        range_deviation_end = abs(wl[-1] - ref_wl[-1])

        if range_deviation_start > tolerance or range_deviation_end > tolerance:
            return False, (
                f"Device {serial} has range [{wl[0]:.1f}, {wl[-1]:.1f}] nm vs "
                f"{ref_serial} range [{ref_wl[0]:.1f}, {ref_wl[-1]:.1f}] nm "
                f"(deviation: {max(range_deviation_start, range_deviation_end):.2f} nm > {tolerance} nm tolerance)"
            )

        # Check alignment across all wavelengths
        deviations = np.abs(wl - ref_wl)
        max_deviation = np.max(deviations)

        if max_deviation > tolerance:
            # Find where maximum deviation occurs
            max_idx = np.argmax(deviations)
            return False, (
                f"Device {serial} wavelengths deviate by up to {max_deviation:.2f} nm "
                f"(at index {max_idx}: {wl[max_idx]:.2f} vs {ref_wl[max_idx]:.2f} nm) "
                f"exceeding {tolerance} nm tolerance"
            )

    return True, None


def get_wavelength_coverage_info(
    device_spectra: List[Dict[str, Any]]
) -> Dict[str, Any]:
    """
    Get wavelength coverage information for all devices.

    Provides summary statistics about wavelength ranges, overlaps, gaps,
    and resolution for visualization and diagnostics.

    Args:
        device_spectra: List of device spectra dicts

    Returns:
        Dict with keys:
            - global_range: (min, max) wavelength across all devices
            - device_ranges: Dict mapping serial -> (min, max, num_points, spacing)
            - overlaps: List of (serial1, serial2, overlap_range) tuples
            - gaps: List of (wavelength_start, wavelength_end) gap ranges
            - total_coverage: Total wavelength range covered (nm)
            - unified_grid_points: Estimated number of points in unified grid

    Example:
        >>> info = get_wavelength_coverage_info(device_spectra)
        >>> print(f"Global range: {info['global_range']}")
        >>> print(f"Device 1 range: {info['device_ranges']['Dev1']}")
    """
    if not device_spectra:
        return {
            'global_range': (0, 0),
            'device_ranges': {},
            'overlaps': [],
            'gaps': [],
            'total_coverage': 0,
            'unified_grid_points': 0
        }

    # Collect device ranges
    device_ranges = {}
    for spec in device_spectra:
        serial = spec.get('serial', 'unknown')
        wl = spec['wavelengths']
        wl_min, wl_max = wl.min(), wl.max()
        spacing = np.median(np.diff(wl))

        device_ranges[serial] = {
            'min': float(wl_min),
            'max': float(wl_max),
            'num_points': len(wl),
            'spacing': float(spacing)
        }

    # Global range
    all_mins = [info['min'] for info in device_ranges.values()]
    all_maxs = [info['max'] for info in device_ranges.values()]
    global_min = min(all_mins)
    global_max = max(all_maxs)
    global_range = (global_min, global_max)
    total_coverage = global_max - global_min

    # Find overlaps between devices
    overlaps = []
    serials = list(device_ranges.keys())
    for i, serial1 in enumerate(serials):
        for serial2 in serials[i+1:]:
            range1 = device_ranges[serial1]
            range2 = device_ranges[serial2]

            # Check for overlap
            overlap_start = max(range1['min'], range2['min'])
            overlap_end = min(range1['max'], range2['max'])

            if overlap_start < overlap_end:
                overlaps.append({
                    'device1': serial1,
                    'device2': serial2,
                    'range': (float(overlap_start), float(overlap_end)),
                    'size': float(overlap_end - overlap_start)
                })

    # Find gaps (uncovered wavelength ranges)
    # Sort devices by min wavelength
    sorted_devices = sorted(
        device_ranges.items(),
        key=lambda x: x[1]['min']
    )

    gaps = []
    for i in range(len(sorted_devices) - 1):
        current_max = sorted_devices[i][1]['max']
        next_min = sorted_devices[i+1][1]['min']

        if next_min > current_max:
            gaps.append({
                'after_device': sorted_devices[i][0],
                'before_device': sorted_devices[i+1][0],
                'range': (float(current_max), float(next_min)),
                'size': float(next_min - current_max)
            })

    # Estimate unified grid points
    finest_spacing = min(info['spacing'] for info in device_ranges.values())
    unified_grid_points = int(np.ceil(total_coverage / finest_spacing)) + 1

    return {
        'global_range': global_range,
        'device_ranges': device_ranges,
        'overlaps': overlaps,
        'gaps': gaps,
        'total_coverage': total_coverage,
        'unified_grid_points': unified_grid_points,
        'finest_spacing': finest_spacing
    }


def interpolate_full_grid(
    device_spectra: List[Dict[str, Any]],
    wavelength_spacing: Optional[float] = None
) -> Tuple[np.ndarray, Dict[str, np.ndarray]]:
    """
    Interpolate all device spectra to a common wavelength grid.

    This is a convenience wrapper around determine_wavelength_grid() and
    interpolate_to_common_grid() that handles the full interpolation workflow.

    Args:
        device_spectra: List of device spectra dicts
        wavelength_spacing: Manual grid spacing in nm (auto-detect if None)

    Returns:
        Tuple of:
            - unified_wavelengths: Common wavelength grid
            - device_intensities: Dict mapping serial -> interpolated intensities

    Example:
        >>> wl, intensities = interpolate_full_grid(device_spectra, spacing=1.0)
    """
    # Determine unified grid
    unified_grid = determine_wavelength_grid(device_spectra, wavelength_spacing)

    # Interpolate all devices
    unified_spectra = {}
    for spec in device_spectra:
        serial = spec['serial']
        interpolated = interpolate_to_common_grid(
            spec['wavelengths'],
            spec['intensities'],
            unified_grid,
            fill_value=np.nan
        )
        unified_spectra[serial] = interpolated

    return unified_grid, unified_spectra
