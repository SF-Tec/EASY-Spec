"""
Export format handlers for the EASY-Spec CLI.

Provides JSON export with metadata sidecars and enhanced CSV export.
"""

import json
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

import numpy as np

# Version information
CLI_VERSION = "1.0.0"
try:
    from importlib.metadata import PackageNotFoundError, version

    EASY_SPEC_VERSION = version("easy-spec")
except PackageNotFoundError:  # running from a source checkout without install
    EASY_SPEC_VERSION = "1.0.0"


def export_spectrum_json(
    serial: str,
    wavelengths: np.ndarray,
    intensities: np.ndarray,
    output_path: Path,
    sample_name: str,
    integration_time: int,
    averaging: int = 1,
    device_info: Optional[Dict[str, Any]] = None,
    ccd_temperature: Optional[float] = None,
    include_metadata: bool = True,
) -> Path:
    """
    Export spectrum data to JSON format.

    Args:
        serial: Device serial number
        wavelengths: Wavelength array in nm
        intensities: Intensity array in counts
        output_path: Output file path (.json)
        sample_name: Sample name/ID
        integration_time: Integration time in microseconds
        averaging: Number of spectra averaged
        device_info: Optional device information dictionary
        ccd_temperature: Optional CCD temperature in Celsius
        include_metadata: Include metadata in export (default: True)

    Returns:
        Path to created JSON file
    """
    # Prepare data structure
    data: Dict[str, Any] = {}

    # Metadata section
    if include_metadata:
        data["metadata"] = {
            "export_timestamp": datetime.now().isoformat(),
            "easy_spec_version": EASY_SPEC_VERSION,
            "cli_version": CLI_VERSION,
            "format_version": "1.0",
        }

        # Device information
        data["device"] = {
            "serial": serial,
            "product_name": device_info.get("product_name") if device_info else None,
            "integration_time_us": integration_time,
            "averaging": averaging,
            "ccd_temperature_c": ccd_temperature,
            "wavelength_range_nm": [float(wavelengths[0]), float(wavelengths[-1])],
            "pixel_count": len(wavelengths),
        }

        if device_info:
            data["device"]["attributes"] = device_info.get("attributes")
            int_limits = device_info.get("integration_time_limits")
            if int_limits:
                data["device"]["integration_time_limits_us"] = list(int_limits)

        # Sample information
        data["sample"] = {
            "sample_id": sample_name,
            "notes": None,  # Can be extended
        }

        # Acquisition parameters
        data["acquisition"] = {
            "dark_corrected": False,
            "calibration_applied": False,
            "smoothing_level": None,
        }

    # Spectrum data
    data["spectrum"] = {
        "wavelengths_nm": wavelengths.tolist(),
        "intensities_counts": intensities.tolist(),
    }

    # Write JSON file
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    return output_path


def export_spectrum_json_compact(
    serial: str,
    wavelengths: np.ndarray,
    intensities: np.ndarray,
    output_path: Path,
) -> Path:
    """
    Export spectrum data to compact JSON format (no metadata).

    Args:
        serial: Device serial number
        wavelengths: Wavelength array in nm
        intensities: Intensity array in counts
        output_path: Output file path (.json)

    Returns:
        Path to created JSON file
    """
    data = {
        "device": serial,
        "wavelengths": wavelengths.tolist(),
        "intensities": intensities.tolist(),
    }

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(data, f, separators=(",", ":"))

    return output_path


def export_metadata_sidecar(
    csv_path: Path,
    serial: str,
    integration_time: int,
    averaging: int = 1,
    sample_name: str = "sample",
    wavelength_range: Optional[tuple[float, float]] = None,
    pixel_count: Optional[int] = None,
    device_info: Optional[Dict[str, Any]] = None,
    ccd_temperature: Optional[float] = None,
) -> Path:
    """
    Create JSON metadata sidecar file for CSV export.

    Follows specification: {csv_filename}.meta.json

    Args:
        csv_path: Path to CSV file
        serial: Device serial number
        integration_time: Integration time in microseconds
        averaging: Number of spectra averaged
        sample_name: Sample ID
        wavelength_range: Tuple of (min_wl, max_wl) in nm
        pixel_count: Number of pixels
        device_info: Device information dictionary
        ccd_temperature: CCD temperature in Celsius

    Returns:
        Path to created metadata file
    """
    metadata_path = Path(str(csv_path) + ".meta.json")

    metadata = {
        "export_info": {
            "timestamp": datetime.now().isoformat(),
            "easy_spec_version": EASY_SPEC_VERSION,
            "cli_version": CLI_VERSION,
            "csv_file": csv_path.name,
        },
        "devices": [
            {
                "device_serial": serial,
                "product_name": device_info.get("product_name") if device_info else None,
                "integration_time": integration_time,
                "averaging": averaging,
                "ccd_temperature": ccd_temperature,
                "wavelength_range": list(wavelength_range) if wavelength_range else None,
                "pixel_count": pixel_count,
            }
        ],
        "sample_info": {
            "sample_id": sample_name,
            "notes": None,
        },
        "acquisition_parameters": {
            "dark_corrected": False,
            "calibration_applied": False,
            "smoothing_level": None,
        },
    }

    with open(metadata_path, "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2, ensure_ascii=False)

    return metadata_path


def export_multi_device_metadata(
    csv_path: Path,
    devices_data: List[Dict[str, Any]],
    sample_name: str = "sample",
    stitching_params: Optional[Dict[str, Any]] = None,
) -> Path:
    """
    Create JSON metadata sidecar for multi-device CSV export.

    Args:
        csv_path: Path to combined CSV file
        devices_data: List of device data dictionaries with keys:
            - serial: Device serial
            - integration_time: Integration time in microseconds
            - averaging: Averaging count
            - wavelength_range: Tuple of (min, max) wavelengths
            - pixel_count: Number of pixels
            - product_name: Product name (optional)
            - ccd_temperature: Temperature (optional)
        sample_name: Sample ID
        stitching_params: Optional wavelength stitching parameters:
            - mode: Combine mode (stitch/interpolate/as-is)
            - spacing: Grid spacing in nm
            - unified_range: Tuple of (min, max) unified wavelengths
            - grid_points: Number of grid points
            - overlaps: List of overlap regions
            - gaps: List of gap regions

    Returns:
        Path to created metadata file
    """
    metadata_path = Path(str(csv_path) + ".meta.json")

    devices = []
    for dev_data in devices_data:
        device_entry = {
            "device_serial": dev_data["serial"],
            "product_name": dev_data.get("product_name"),
            "integration_time": dev_data["integration_time"],
            "averaging": dev_data.get("averaging", 1),
            "ccd_temperature": dev_data.get("ccd_temperature"),
            "wavelength_range": list(dev_data["wavelength_range"]) if dev_data.get("wavelength_range") else None,
            "pixel_count": dev_data.get("pixel_count"),
        }
        devices.append(device_entry)

    metadata = {
        "export_info": {
            "timestamp": datetime.now().isoformat(),
            "easy_spec_version": EASY_SPEC_VERSION,
            "cli_version": CLI_VERSION,
            "csv_file": csv_path.name,
            "export_type": "multi_device_stitched" if stitching_params else "multi_device",
        },
        "devices": devices,
        "sample_info": {
            "sample_id": sample_name,
            "notes": None,
        },
        "acquisition_parameters": {
            "dark_corrected": False,
            "calibration_applied": False,
            "smoothing_level": None,
        },
    }

    # Add wavelength stitching information if provided
    if stitching_params:
        metadata["wavelength_stitching"] = {
            "mode": stitching_params.get("mode"),
            "wavelength_spacing_nm": stitching_params.get("spacing"),
            "unified_range_nm": stitching_params.get("unified_range"),
            "grid_points": stitching_params.get("grid_points"),
            "overlaps": stitching_params.get("overlaps", []),
            "gaps": stitching_params.get("gaps", []),
            "note": "NaN values in CSV indicate wavelengths outside a device's range"
        }

    with open(metadata_path, "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2, ensure_ascii=False)

    return metadata_path


def export_csv_with_metadata_header(
    serial: str,
    wavelengths: np.ndarray,
    intensities: np.ndarray,
    output_path: Path,
    sample_name: str,
    integration_time: int,
    averaging: int = 1,
    device_info: Optional[Dict[str, Any]] = None,
    ccd_temperature: Optional[float] = None,
) -> Path:
    """
    Export spectrum to CSV with metadata header comments.

    Args:
        serial: Device serial number
        wavelengths: Wavelength array in nm
        intensities: Intensity array in counts
        output_path: Output file path (.csv)
        sample_name: Sample name/ID
        integration_time: Integration time in microseconds
        averaging: Number of spectra averaged
        device_info: Optional device information dictionary
        ccd_temperature: Optional CCD temperature in Celsius

    Returns:
        Path to created CSV file
    """
    with open(output_path, "w", encoding="utf-8") as f:
        # Write metadata header
        f.write("# EASY-Spec Spectrum Export\n")
        f.write(f"# Device: {serial}\n")

        if device_info and "product_name" in device_info:
            f.write(f"# Product: {device_info['product_name']}\n")

        f.write(f"# Timestamp: {datetime.now().isoformat()}\n")
        f.write(f"# Integration Time: {integration_time} μs\n")
        f.write(f"# Averaging: {averaging}\n")
        f.write(f"# Sample ID: {sample_name}\n")

        if ccd_temperature is not None:
            f.write(f"# CCD Temperature: {ccd_temperature:.1f} °C\n")

        f.write(f"# EASY-Spec Version: {EASY_SPEC_VERSION}\n")
        f.write("#\n")

        # Write data header and rows
        f.write("Wavelength(nm),Intensity(counts)\n")
        for wl, intensity in zip(wavelengths, intensities):
            f.write(f"{wl:.2f},{intensity:.0f}\n")

    return output_path


def validate_spectrum_data(
    wavelengths: np.ndarray,
    intensities: np.ndarray,
) -> tuple[bool, Optional[str]]:
    """
    Validate spectrum data integrity.

    Checks per specification:
    - Wavelength array length matches intensity array length
    - No NaN or Inf values in data
    - Wavelengths monotonically increasing
    - Intensities within valid range (0 to 2^16-1)

    Args:
        wavelengths: Wavelength array
        intensities: Intensity array

    Returns:
        Tuple of (is_valid, error_message)
    """
    # Length check
    if len(wavelengths) != len(intensities):
        return False, f"Array length mismatch: wavelengths={len(wavelengths)}, intensities={len(intensities)}"

    # NaN/Inf check
    if np.any(np.isnan(wavelengths)) or np.any(np.isinf(wavelengths)):
        return False, "Wavelength array contains NaN or Inf values"

    if np.any(np.isnan(intensities)) or np.any(np.isinf(intensities)):
        return False, "Intensity array contains NaN or Inf values"

    # Monotonic check
    if not np.all(np.diff(wavelengths) > 0):
        return False, "Wavelengths are not monotonically increasing"

    # Intensity range check (16-bit ADC)
    if np.any(intensities < 0) or np.any(intensities > 65535):
        return False, f"Intensities outside valid range [0, 65535]: min={np.min(intensities)}, max={np.max(intensities)}"

    return True, None
