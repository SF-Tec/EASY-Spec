"""
Main CLI entry point for EASY-Spec.
"""

import logging
from datetime import datetime
from pathlib import Path
from typing import Optional

import numpy as np
import typer
from rich.console import Console

from easy_spec.errors import OptoskyConfigurationError, SpectrometerNotFoundError
from easy_spec import Calibration, Spectrometer, Spectrum, managed_spectrometer

# Import export format handlers
from easy_spec.cli.export_formats import (
    CLI_VERSION,
    EASY_SPEC_VERSION,
    export_csv_with_metadata_header,
    export_metadata_sidecar,
    export_multi_device_metadata,
    export_spectrum_json,
    export_spectrum_json_compact,
    validate_spectrum_data,
)
from easy_spec.cli.wavelength_stitching import (
    get_wavelength_coverage_info,
    interpolate_full_grid,
    validate_wavelength_compatibility,
)

app = typer.Typer(
    name="easy-spec",
    help="EASY-Spec: Optosky spectrometer control CLI",
    no_args_is_help=True,
)

console = Console()

# Configure basic logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("easy-spec.log"),
        logging.StreamHandler(),
    ],
)
logger = logging.getLogger("easy-spec.cli")


def export_csv(
    serial: str,
    wavelengths: np.ndarray,
    intensities: np.ndarray,
    output_path: Optional[Path] = None,
    sample_name: str = "sample",
) -> Path:
    """
    Export spectrum data to CSV file.

    Args:
        serial: Device serial number
        wavelengths: Wavelength array in nm
        intensities: Intensity array in counts
        output_path: Optional output file path. If None, auto-generates filename
        sample_name: Sample name for auto-generated filename

    Returns:
        Path to created CSV file
    """
    if output_path is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{timestamp}_{sample_name}_{serial}.csv"
        output_path = Path(filename)

    logger.info(f"Exporting spectrum to {output_path}")

    with open(output_path, "w", encoding="utf-8") as f:
        f.write("Wavelength(nm),Intensity(counts)\n")
        for wl, intensity in zip(wavelengths, intensities):
            f.write(f"{wl:.2f},{intensity:.0f}\n")

    logger.info(f"Successfully exported {len(wavelengths)} data points to {output_path}")
    return output_path


@app.command("list-devices")
def list_devices():
    """Discover and list all connected Optosky spectrometers."""
    try:
        devices = Spectrometer.discover_spectrometers()

        if not devices:
            console.print("[yellow]No Optosky spectrometers found[/]\n")
            console.print("Troubleshooting:")
            console.print("  - Check USB connections")
            console.print("  - Verify Optosky drivers are installed")
            console.print("  - Ensure devices are powered on")
            raise typer.Exit(1)

        console.print(f"\n[bold green]Found {len(devices)} Optosky spectrometer(s):[/]")
        for serial in devices:
            console.print(f"  - {serial}")
        console.print()

    except typer.Exit:
        raise
    except SpectrometerNotFoundError:
        console.print("[yellow]No Optosky spectrometers found[/]")
        raise typer.Exit(1) from None
    except Exception as e:
        console.print(f"[red]Error: {str(e)}[/]")
        raise typer.Exit(4) from e


@app.command("device-info")
def device_info(serial: str = typer.Argument(..., help="Device serial number")):
    """Get information about a specific device."""
    try:
        # Verify device exists
        available_devices = Spectrometer.discover_spectrometers()
        if serial not in available_devices:
            console.print(f"[red]Device '{serial}' not found[/]\n")
            console.print("Available devices:")
            for dev in available_devices:
                console.print(f"  - {dev}")
            raise typer.Exit(1)

        # Open and initialize device to get accurate information
        # Note: Many DLL functions require the device to be open and initialized
        with managed_spectrometer(serial):
            # Initialize device (required for integration time limits and other info)
            Spectrometer.initialize_spectrometer(serial)

            # Get device info (now that device is open and initialized)
            info = Spectrometer.quick_device_info(serial)

            # Display info
            console.print(f"\n[bold cyan]Device Information:[/] {serial}\n")
            console.print(f"  Product Name: {info.get('product_name', 'Unknown')}")
            console.print(f"  Attributes: 0x{info.get('attributes', 0):08x}")

            int_limits = info.get("integration_time_limits")
            if int_limits:
                console.print(
                    f"  Integration Range: {int_limits[0]:,} - {int_limits[1]:,} us"
                )

            if "effective_pixels" in info:
                console.print(f"  Pixel Count: {info['effective_pixels']}")

            console.print()

    except typer.Exit:
        raise
    except (OptoskyConfigurationError, SpectrometerNotFoundError) as e:
        console.print(f"[red]{str(e)}[/]")
        raise typer.Exit(1) from e
    except Exception as e:
        console.print(f"[red]Error: {str(e)}[/]")
        raise typer.Exit(4) from e


@app.command("test-device")
def test_device(serial: str = typer.Argument(..., help="Device serial number")):
    """Perform basic device health check."""
    try:
        console.print(f"Testing device: {serial}\n")
        logger.info(f"Starting device test for {serial}")

        # Test 1: Discovery
        devices = Spectrometer.discover_spectrometers()
        if serial in devices:
            console.print("[green]OK Device Discovery: Found[/]")
        else:
            console.print("[red]FAIL Device Discovery: Not found[/]")
            logger.error(f"Device {serial} not found during discovery")
            raise typer.Exit(2)

        # Test 2: Connection
        try:
            with managed_spectrometer(serial):
                console.print("[green]OK Device Connection: Success[/]")

                # Test 3: Initialization
                Spectrometer.initialize_spectrometer(serial)
                console.print("[green]OK Device Initialization: Success[/]")

                # Test 4: Basic info
                _info = Spectrometer.quick_device_info(serial)
                console.print("[green]OK Device Information: Retrieved[/]")

            console.print(
                f"\n[bold green]Device {serial} passed all basic health checks![/]\n"
            )
            logger.info(f"Device {serial} passed all health checks")

        except Exception as e:
            console.print(f"[red]FAIL Device Test: {str(e)}[/]")
            logger.error(f"Device test failed for {serial}: {str(e)}")
            raise typer.Exit(2) from e

    except typer.Exit:
        raise
    except Exception as e:
        console.print(f"[red]Error: {str(e)}[/]")
        logger.error(f"Error during device test: {str(e)}")
        raise typer.Exit(4) from e


@app.command("acquire")
def acquire_spectrum(
    serial: str = typer.Argument(..., help="Device serial number"),
    integration_time: int = typer.Option(
        10000, "--integration-time", "-i", help="Integration time in microseconds"
    ),
    output: Optional[str] = typer.Option(
        None, "--output", "-o", help="Output file path (auto-generated if not specified)"
    ),
    sample: str = typer.Option("sample", "--sample", "-s", help="Sample name for filename"),
    average_count: int = typer.Option(
        1, "--average-count", "-a", help="Number of spectra to average"
    ),
    format: str = typer.Option(
        "csv", "--format", "-f", help="Export format: csv, json, or both"
    ),
    metadata: bool = typer.Option(
        True, "--metadata/--no-metadata", help="Create metadata sidecar file"
    ),
    enhanced_csv: bool = typer.Option(
        False, "--enhanced-csv", help="Use enhanced CSV format with metadata header"
    ),
):
    """
    Acquire spectrum from device and export to file.

    Supports CSV and JSON export formats with optional metadata sidecars.

    Examples:
        # Basic CSV export
        easy-spec acquire ATP2048L-USB -i 10000 -s "sample_1"

        # JSON export
        easy-spec acquire ATP2048L-USB -i 10000 -f json -s "sample_1"

        # Both formats with metadata
        easy-spec acquire ATP2048L-USB -i 10000 -f both --metadata -s "sample_1"

        # Enhanced CSV with metadata header
        easy-spec acquire ATP2048L-USB -i 10000 --enhanced-csv -s "sample_1"
    """
    try:
        console.print(f"Acquiring spectrum from device: {serial}\n")
        logger.info(f"Starting spectrum acquisition for {serial} with integration_time={integration_time}us, averaging={average_count}, format={format}")

        # Validate format option
        if format not in ["csv", "json", "both"]:
            console.print(f"[red]Invalid format: {format}. Must be 'csv', 'json', or 'both'[/]")
            raise typer.Exit(3)

        # Verify device exists
        available_devices = Spectrometer.discover_spectrometers()
        if serial not in available_devices:
            console.print(f"[red]Device '{serial}' not found[/]\n")
            console.print("Available devices:")
            for dev in available_devices:
                console.print(f"  - {dev}")
            logger.error(f"Device {serial} not found")
            raise typer.Exit(1)

        with managed_spectrometer(serial):
            # Initialize device
            Spectrometer.initialize_spectrometer(serial)
            console.print("[green]Device initialized[/]")

            # Get device info for metadata
            device_info = Spectrometer.quick_device_info(serial)

            # Set integration time
            Spectrum.set_integration_time(serial, integration_time)
            console.print(f"Integration time set to {integration_time:,} us")
            logger.info(f"Integration time set to {integration_time}us")

            # Acquire spectrum with averaging
            console.print(f"Acquiring spectrum (averaging {average_count} spectra)...")
            intensities = Spectrum.acquire_spectrum(serial, integration_time, average_count=average_count)
            console.print(f"[green]Spectrum acquired: {len(intensities)} pixels[/]")
            logger.info(f"Spectrum acquired: {len(intensities)} data points")

            # Get wavelength calibration
            wavelengths = Calibration.get_wavelengths(serial)
            console.print(f"Wavelength range: {wavelengths[0]:.2f} - {wavelengths[-1]:.2f} nm")

            # Convert to numpy arrays for validation and export
            wavelengths = np.array(wavelengths)
            intensities = np.array(intensities)

            # Validate data
            is_valid, error_msg = validate_spectrum_data(wavelengths, intensities)
            if not is_valid:
                console.print(f"[yellow]Warning: Data validation failed: {error_msg}[/]")
                logger.warning(f"Data validation warning: {error_msg}")

            # Get optional CCD temperature
            ccd_temp = None
            try:
                from easy_spec import Advanced
                ccd_temp = Advanced.get_ccd_temperature(serial)
            except Exception:
                pass  # Temperature not available on all devices

            # Determine output paths
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            base_filename = f"{timestamp}_{sample}_{serial}"

            if output:
                # User specified output path
                output_base = Path(output).with_suffix('')
                csv_path = output_base.with_suffix('.csv') if format in ["csv", "both"] else None
                json_path = output_base.with_suffix('.json') if format in ["json", "both"] else None
            else:
                # Auto-generate filenames
                csv_path = Path(f"{base_filename}.csv") if format in ["csv", "both"] else None
                json_path = Path(f"{base_filename}.json") if format in ["json", "both"] else None

            exported_files = []

            # Export CSV
            if csv_path:
                if enhanced_csv:
                    export_csv_with_metadata_header(
                        serial, wavelengths, intensities, csv_path,
                        sample, integration_time, average_count,
                        device_info, ccd_temp
                    )
                else:
                    export_csv(serial, wavelengths, intensities, csv_path, sample)

                exported_files.append(csv_path)
                console.print(f"  ✓ CSV: {csv_path.name}")
                logger.info(f"Exported CSV to {csv_path}")

                # Create metadata sidecar for CSV
                if metadata and not enhanced_csv:
                    meta_path = export_metadata_sidecar(
                        csv_path, serial, integration_time, average_count,
                        sample, (float(wavelengths[0]), float(wavelengths[-1])),
                        len(wavelengths), device_info, ccd_temp
                    )
                    exported_files.append(meta_path)
                    console.print(f"  ✓ Metadata: {meta_path.name}")
                    logger.info(f"Created metadata sidecar: {meta_path}")

            # Export JSON
            if json_path:
                export_spectrum_json(
                    serial, wavelengths, intensities, json_path,
                    sample, integration_time, average_count,
                    device_info, ccd_temp, include_metadata=True
                )
                exported_files.append(json_path)
                console.print(f"  ✓ JSON: {json_path.name}")
                logger.info(f"Exported JSON to {json_path}")

            console.print(f"\n[bold green]✓ Spectrum exported successfully[/]")
            console.print(f"  Files created: {len(exported_files)}\n")
            logger.info(f"Spectrum acquisition completed successfully, {len(exported_files)} files created")

    except typer.Exit:
        raise
    except (OptoskyConfigurationError, SpectrometerNotFoundError) as e:
        console.print(f"[red]{str(e)}[/]")
        logger.error(f"Acquisition error: {str(e)}")
        raise typer.Exit(1) from e
    except Exception as e:
        console.print(f"[red]Error: {str(e)}[/]")
        logger.error(f"Unexpected error during acquisition: {str(e)}")
        raise typer.Exit(4) from e


@app.command("acquire-dark")
def acquire_dark_spectrum(
    serial: str = typer.Argument(..., help="Device serial number"),
    integration_time: int = typer.Option(
        10000, "--integration-time", "-i", help="Integration time in microseconds"
    ),
    output: Optional[str] = typer.Option(
        None, "--output", "-o", help="Output file path (auto-generated if not specified)"
    ),
    sample: str = typer.Option("dark", "--sample", "-s", help="Sample name for filename"),
    average_count: int = typer.Option(
        1, "--average-count", "-a", help="Number of dark spectra to average"
    ),
    format: str = typer.Option(
        "csv", "--format", "-f", help="Export format: csv, json, or both"
    ),
    metadata: bool = typer.Option(
        True, "--metadata/--no-metadata", help="Create metadata sidecar file"
    ),
    enhanced_csv: bool = typer.Option(
        False, "--enhanced-csv", help="Use enhanced CSV format with metadata header"
    ),
):
    """
    Acquire dark spectrum from device and export to file.

    Dark spectrum is used for dark current correction and calibration.
    Acquired with the light source off or shutter closed.

    Supports CSV and JSON export formats with optional metadata sidecars.

    Examples:
        # Basic dark spectrum acquisition
        easy-spec acquire-dark ATP2048L-USB -i 10000 -s "dark_ref"

        # Averaged dark spectrum with JSON export
        easy-spec acquire-dark ATP2048L-USB -i 10000 -a 5 -f json -s "dark_ref"

        # Enhanced CSV with metadata header
        easy-spec acquire-dark ATP2048L-USB -i 10000 --enhanced-csv -s "dark_cal"
    """
    try:
        console.print(f"[bold cyan]Acquiring dark spectrum from device:[/] {serial}\n")
        logger.info(f"Starting dark spectrum acquisition for {serial} with integration_time={integration_time}us, averaging={average_count}, format={format}")

        # Validate format option
        if format not in ["csv", "json", "both"]:
            console.print(f"[red]Invalid format: {format}. Must be 'csv', 'json', or 'both'[/]")
            raise typer.Exit(3)

        # Verify device exists
        available_devices = Spectrometer.discover_spectrometers()
        if serial not in available_devices:
            console.print(f"[red]Device '{serial}' not found[/]\n")
            console.print("Available devices:")
            for dev in available_devices:
                console.print(f"  - {dev}")
            logger.error(f"Device {serial} not found")
            raise typer.Exit(1)

        console.print("[yellow]⚠ Ensure light source is OFF or shutter is CLOSED[/]\n")

        with managed_spectrometer(serial):
            # Initialize device
            Spectrometer.initialize_spectrometer(serial)
            console.print("[green]Device initialized[/]")

            # Get device info for metadata
            device_info = Spectrometer.quick_device_info(serial)

            # Set integration time
            Spectrum.set_integration_time(serial, integration_time)
            console.print(f"Integration time set to {integration_time:,} us")
            logger.info(f"Integration time set to {integration_time}us")

            # Acquire dark spectrum with averaging
            console.print(f"Acquiring dark spectrum (averaging {average_count} spectra)...")
            intensities = Spectrum.acquire_dark_spectrum(serial, integration_time, average_count=average_count)
            console.print(f"[green]Dark spectrum acquired: {len(intensities)} pixels[/]")
            logger.info(f"Dark spectrum acquired: {len(intensities)} data points")

            # Get wavelength calibration
            wavelengths = Calibration.get_wavelengths(serial)
            console.print(f"Wavelength range: {wavelengths[0]:.2f} - {wavelengths[-1]:.2f} nm")

            # Convert to numpy arrays for validation and export
            wavelengths = np.array(wavelengths)
            intensities = np.array(intensities)

            # Validate data
            is_valid, error_msg = validate_spectrum_data(wavelengths, intensities)
            if not is_valid:
                console.print(f"[yellow]Warning: Data validation failed: {error_msg}[/]")
                logger.warning(f"Data validation warning: {error_msg}")

            # Get optional CCD temperature
            ccd_temp = None
            try:
                from easy_spec import Advanced
                ccd_temp = Advanced.get_ccd_temperature(serial)
            except Exception:
                pass  # Temperature not available on all devices

            # Determine output paths
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            base_filename = f"{timestamp}_{sample}_{serial}"

            if output:
                # User specified output path
                output_base = Path(output).with_suffix('')
                csv_path = output_base.with_suffix('.csv') if format in ["csv", "both"] else None
                json_path = output_base.with_suffix('.json') if format in ["json", "both"] else None
            else:
                # Auto-generate filenames
                csv_path = Path(f"{base_filename}.csv") if format in ["csv", "both"] else None
                json_path = Path(f"{base_filename}.json") if format in ["json", "both"] else None

            exported_files = []

            # Export CSV
            if csv_path:
                if enhanced_csv:
                    export_csv_with_metadata_header(
                        serial, wavelengths, intensities, csv_path,
                        sample, integration_time, average_count,
                        device_info, ccd_temp
                    )
                else:
                    export_csv(serial, wavelengths, intensities, csv_path, sample)

                exported_files.append(csv_path)
                console.print(f"  ✓ CSV: {csv_path.name}")
                logger.info(f"Exported dark spectrum CSV to {csv_path}")

                # Create metadata sidecar for CSV
                if metadata and not enhanced_csv:
                    meta_path = export_metadata_sidecar(
                        csv_path, serial, integration_time, average_count,
                        sample, (float(wavelengths[0]), float(wavelengths[-1])),
                        len(wavelengths), device_info, ccd_temp
                    )
                    exported_files.append(meta_path)
                    console.print(f"  ✓ Metadata: {meta_path.name}")
                    logger.info(f"Created metadata sidecar: {meta_path}")

            # Export JSON
            if json_path:
                export_spectrum_json(
                    serial, wavelengths, intensities, json_path,
                    sample, integration_time, average_count,
                    device_info, ccd_temp, include_metadata=True
                )
                exported_files.append(json_path)
                console.print(f"  ✓ JSON: {json_path.name}")
                logger.info(f"Exported dark spectrum JSON to {json_path}")

            console.print(f"\n[bold green]✓ Dark spectrum exported successfully[/]")
            console.print(f"  Files created: {len(exported_files)}\n")
            logger.info(f"Dark spectrum acquisition completed successfully, {len(exported_files)} files created")

    except typer.Exit:
        raise
    except (OptoskyConfigurationError, SpectrometerNotFoundError) as e:
        console.print(f"[red]{str(e)}[/]")
        logger.error(f"Dark spectrum acquisition error: {str(e)}")
        raise typer.Exit(1) from e
    except Exception as e:
        console.print(f"[red]Error: {str(e)}[/]")
        logger.error(f"Unexpected error during dark spectrum acquisition: {str(e)}")
        raise typer.Exit(4) from e


@app.command("acquire-white")
def acquire_white_reference(
    serial: str = typer.Argument(..., help="Device serial number"),
    integration_time: int = typer.Option(
        10000, "--integration-time", "-i", help="Integration time in microseconds"
    ),
    output: Optional[str] = typer.Option(
        None, "--output", "-o", help="Output file path (auto-generated if not specified)"
    ),
    sample: str = typer.Option("white_ref", "--sample", "-s", help="Sample name for filename"),
    average_count: int = typer.Option(
        1, "--average-count", "-a", help="Number of white reference spectra to average"
    ),
    format: str = typer.Option(
        "csv", "--format", "-f", help="Export format: csv, json, or both"
    ),
    metadata: bool = typer.Option(
        True, "--metadata/--no-metadata", help="Create metadata sidecar file"
    ),
    enhanced_csv: bool = typer.Option(
        False, "--enhanced-csv", help="Use enhanced CSV format with metadata header"
    ),
):
    """
    Acquire white reference spectrum from device and export to file.

    White reference spectrum is used for reflectance/transmittance calibration.
    Must be acquired with a certified white reference target:
    - Diffuse reflectance standard (e.g., Spectralon, BaSO4)
    - White calibration tile
    - Integrating sphere with stable light source

    Supports CSV and JSON export formats with optional metadata sidecars.

    Examples:
        # Basic white reference acquisition
        easy-spec acquire-white ATP2048L-USB -i 10000 -s "white_std"

        # Averaged white reference with JSON export
        easy-spec acquire-white ATP2048L-USB -i 10000 -a 10 -f json -s "white_cal"

        # Enhanced CSV with metadata header
        easy-spec acquire-white ATP2048L-USB -i 10000 --enhanced-csv -s "white_baseline"
    """
    try:
        console.print(f"[bold cyan]Acquiring white reference from device:[/] {serial}\n")
        logger.info(f"Starting white reference acquisition for {serial} with integration_time={integration_time}us, averaging={average_count}, format={format}")

        # Validate format option
        if format not in ["csv", "json", "both"]:
            console.print(f"[red]Invalid format: {format}. Must be 'csv', 'json', or 'both'[/]")
            raise typer.Exit(3)

        # Verify device exists
        available_devices = Spectrometer.discover_spectrometers()
        if serial not in available_devices:
            console.print(f"[red]Device '{serial}' not found[/]\n")
            console.print("Available devices:")
            for dev in available_devices:
                console.print(f"  - {dev}")
            logger.error(f"Device {serial} not found")
            raise typer.Exit(1)

        console.print("[yellow]⚠ Ensure white reference target is properly positioned[/]")
        console.print("[yellow]  Examples: Spectralon tile, BaSO4 standard, white calibration target[/]\n")

        with managed_spectrometer(serial):
            # Initialize device
            Spectrometer.initialize_spectrometer(serial)
            console.print("[green]Device initialized[/]")

            # Get device info for metadata
            device_info = Spectrometer.quick_device_info(serial)

            # Set integration time
            Spectrum.set_integration_time(serial, integration_time)
            console.print(f"Integration time set to {integration_time:,} us")
            logger.info(f"Integration time set to {integration_time}us")

            # Acquire white reference spectrum with averaging
            console.print(f"Acquiring white reference (averaging {average_count} spectra)...")
            # A white reference is a normal acquisition taken with the white target in place
            intensities = Spectrum.acquire_spectrum(serial, integration_time, average_count=average_count)
            console.print(f"[green]White reference acquired: {len(intensities)} pixels[/]")
            logger.info(f"White reference acquired: {len(intensities)} data points")

            # Get wavelength calibration
            wavelengths = Calibration.get_wavelengths(serial)
            console.print(f"Wavelength range: {wavelengths[0]:.2f} - {wavelengths[-1]:.2f} nm")

            # Convert to numpy arrays for validation and export
            wavelengths = np.array(wavelengths)
            intensities = np.array(intensities)

            # Quality check - warn if intensities are too low
            mean_intensity = np.mean(intensities)
            max_intensity = np.max(intensities)
            if mean_intensity < 1000:
                console.print(f"[yellow]⚠ Warning: Low white reference intensity (mean: {mean_intensity:.0f})[/]")
                console.print("[yellow]  Consider increasing integration time or checking light source[/]")
                logger.warning(f"Low white reference intensity: mean={mean_intensity:.0f}")

            if max_intensity > 60000:
                console.print(f"[yellow]⚠ Warning: Possible saturation (max: {max_intensity:.0f})[/]")
                console.print("[yellow]  Consider reducing integration time to avoid clipping[/]")
                logger.warning(f"Possible saturation in white reference: max={max_intensity:.0f}")

            console.print(f"Quality check: Mean={mean_intensity:.0f}, Max={max_intensity:.0f}, Min={np.min(intensities):.0f}")

            # Validate data
            is_valid, error_msg = validate_spectrum_data(wavelengths, intensities)
            if not is_valid:
                console.print(f"[yellow]Warning: Data validation failed: {error_msg}[/]")
                logger.warning(f"Data validation warning: {error_msg}")

            # Get optional CCD temperature
            ccd_temp = None
            try:
                from easy_spec import Advanced
                ccd_temp = Advanced.get_ccd_temperature(serial)
            except Exception:
                pass  # Temperature not available on all devices

            # Determine output paths
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            base_filename = f"{timestamp}_{sample}_{serial}"

            if output:
                # User specified output path
                output_base = Path(output).with_suffix('')
                csv_path = output_base.with_suffix('.csv') if format in ["csv", "both"] else None
                json_path = output_base.with_suffix('.json') if format in ["json", "both"] else None
            else:
                # Auto-generate filenames
                csv_path = Path(f"{base_filename}.csv") if format in ["csv", "both"] else None
                json_path = Path(f"{base_filename}.json") if format in ["json", "both"] else None

            exported_files = []

            # Export CSV
            if csv_path:
                if enhanced_csv:
                    export_csv_with_metadata_header(
                        serial, wavelengths, intensities, csv_path,
                        sample, integration_time, average_count,
                        device_info, ccd_temp
                    )
                else:
                    export_csv(serial, wavelengths, intensities, csv_path, sample)

                exported_files.append(csv_path)
                console.print(f"  ✓ CSV: {csv_path.name}")
                logger.info(f"Exported white reference CSV to {csv_path}")

                # Create metadata sidecar for CSV
                if metadata and not enhanced_csv:
                    meta_path = export_metadata_sidecar(
                        csv_path, serial, integration_time, average_count,
                        sample, (float(wavelengths[0]), float(wavelengths[-1])),
                        len(wavelengths), device_info, ccd_temp
                    )
                    exported_files.append(meta_path)
                    console.print(f"  ✓ Metadata: {meta_path.name}")
                    logger.info(f"Created metadata sidecar: {meta_path}")

            # Export JSON
            if json_path:
                export_spectrum_json(
                    serial, wavelengths, intensities, json_path,
                    sample, integration_time, average_count,
                    device_info, ccd_temp, include_metadata=True
                )
                exported_files.append(json_path)
                console.print(f"  ✓ JSON: {json_path.name}")
                logger.info(f"Exported white reference JSON to {json_path}")

            console.print(f"\n[bold green]✓ White reference exported successfully[/]")
            console.print(f"  Files created: {len(exported_files)}\n")
            logger.info(f"White reference acquisition completed successfully, {len(exported_files)} files created")

    except typer.Exit:
        raise
    except (OptoskyConfigurationError, SpectrometerNotFoundError) as e:
        console.print(f"[red]{str(e)}[/]")
        logger.error(f"White reference acquisition error: {str(e)}")
        raise typer.Exit(1) from e
    except Exception as e:
        console.print(f"[red]Error: {str(e)}[/]")
        logger.error(f"Unexpected error during white reference acquisition: {str(e)}")
        raise typer.Exit(4) from e


@app.command("multi-acquire")
def multi_acquire_spectrum(
    integration_time: int = typer.Option(
        10000, "--integration-time", "-i", help="Integration time in microseconds"
    ),
    output_dir: Optional[str] = typer.Option(
        None, "--output-dir", "-o", help="Output directory for files (current dir if not specified)"
    ),
    sample: str = typer.Option("sample", "--sample", "-s", help="Sample name for filenames"),
    average_count: int = typer.Option(
        1, "--average-count", "-a", help="Number of spectra to average per device"
    ),
    combined: bool = typer.Option(
        False, "--combined", "-c", help="Export combined multi-device file"
    ),
    devices: Optional[str] = typer.Option(
        None, "--devices", "-d", help="Comma-separated list of device serials (all devices if not specified)"
    ),
    format: str = typer.Option(
        "csv", "--format", "-f", help="Export format: csv, json, or both"
    ),
    metadata: bool = typer.Option(
        True, "--metadata/--no-metadata", help="Create metadata sidecar files"
    ),
    combine_mode: str = typer.Option(
        "stitch", "--combine-mode", help="Wavelength combination mode: stitch, interpolate, or as-is"
    ),
    wavelength_spacing: Optional[float] = typer.Option(
        None, "--wavelength-spacing", help="Custom wavelength grid spacing in nm (auto-detect if not specified)"
    ),
):
    """
    Sequential multi-device spectrum acquisition.

    Acquires spectra from multiple devices sequentially (one at a time),
    following the specification requirement for software-triggered sequential operation.

    Combine modes:
        - stitch: Interpolate to unified grid, NaN for out-of-range (default)
        - interpolate: Interpolate all devices to same grid (forces overlap)
        - as-is: Use first device's wavelengths (no interpolation, devices must match)

    Examples:
        # Acquire from all connected devices
        easy-spec multi-acquire -i 10000 -s blood_sample_1

        # Acquire from specific devices
        easy-spec multi-acquire -i 10000 -d "ATP2048L-USB,ATP2048S-001"

        # Create combined CSV with wavelength stitching (UV-VIS + NIR)
        easy-spec multi-acquire -i 10000 -s water --combined --combine-mode stitch

        # Force interpolation mode with custom spacing
        easy-spec multi-acquire -i 10000 -s sample --combined --combine-mode interpolate --wavelength-spacing 0.5
    """
    try:
        console.print("[bold cyan]Sequential Multi-Device Acquisition[/]\n")
        logger.info(f"Starting multi-acquire: integration_time={integration_time}us, sample={sample}, averaging={average_count}, combine_mode={combine_mode}")

        # Validate options
        if format not in ["csv", "json", "both"]:
            console.print(f"[red]Invalid format: {format}. Must be 'csv', 'json', or 'both'[/]")
            raise typer.Exit(3)

        if combine_mode not in ["stitch", "interpolate", "as-is"]:
            console.print(f"[red]Invalid combine mode: {combine_mode}. Must be 'stitch', 'interpolate', or 'as-is'[/]")
            raise typer.Exit(3)

        if wavelength_spacing is not None and wavelength_spacing <= 0:
            console.print(f"[red]Invalid wavelength spacing: {wavelength_spacing}. Must be positive[/]")
            raise typer.Exit(3)

        # Determine output directory
        if output_dir:
            out_dir = Path(output_dir)
            out_dir.mkdir(parents=True, exist_ok=True)
        else:
            out_dir = Path.cwd()

        # Discover devices
        all_devices = Spectrometer.discover_spectrometers()

        # Filter devices if specified
        if devices:
            requested_devices = [d.strip() for d in devices.split(",")]
            target_devices = [d for d in requested_devices if d in all_devices]

            # Warn about missing devices
            missing = set(requested_devices) - set(target_devices)
            if missing:
                console.print(f"[yellow]Warning: Devices not found: {', '.join(missing)}[/]")
        else:
            target_devices = all_devices

        if not target_devices:
            console.print("[red]No devices available for acquisition[/]")
            raise typer.Exit(1)

        console.print(f"[green]Found {len(target_devices)} device(s) for acquisition:[/]")
        for dev in target_devices:
            console.print(f"  • {dev}")
        console.print()

        # Storage for combined export
        device_spectra_list = []
        acquisition_results = []

        # Sequential acquisition loop
        for idx, serial in enumerate(target_devices, 1):
            console.print(f"[bold]Device {idx}/{len(target_devices)}: {serial}[/]")

            try:
                with managed_spectrometer(serial):
                    # Initialize
                    Spectrometer.initialize_spectrometer(serial)
                    console.print(f"  ✓ Initialized")

                    # Get device info
                    device_info = Spectrometer.quick_device_info(serial)

                    # Set integration time
                    Spectrum.set_integration_time(serial, integration_time)
                    console.print(f"  ✓ Integration time: {integration_time:,} μs")

                    # Acquire spectrum
                    console.print(f"  ⏳ Acquiring spectrum (averaging {average_count})...")
                    intensities = Spectrum.acquire_spectrum(serial, integration_time, average_count=average_count)

                    # Get wavelength calibration
                    wavelengths = Calibration.get_wavelengths(serial)

                    # Convert to numpy arrays (required by the JSON export and stitching)
                    wavelengths = np.asarray(wavelengths, dtype=float)
                    intensities = np.asarray(intensities, dtype=float)

                    console.print(f"  ✓ Acquired {len(intensities)} pixels")
                    console.print(f"  ✓ Wavelength range: {wavelengths[0]:.2f} - {wavelengths[-1]:.2f} nm")

                    # Store for combined export
                    if combined:
                        device_spectra_list.append({
                            'serial': serial,
                            'wavelengths': wavelengths,
                            'intensities': intensities,
                            'product_name': device_info.get('product_name'),
                            'integration_time': integration_time,
                            'averaging': average_count,
                            'wavelength_range': (float(wavelengths[0]), float(wavelengths[-1])),
                            'pixel_count': len(wavelengths)
                        })

                    # Export individual files
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                    base_filename = f"{timestamp}_{sample}_{serial}"
                    exported_files = []

                    # CSV export
                    if format in ["csv", "both"]:
                        csv_path = out_dir / f"{base_filename}.csv"
                        export_csv(serial, wavelengths, intensities, csv_path, sample)
                        exported_files.append(csv_path)
                        console.print(f"  ✓ CSV: {csv_path.name}")

                        # Metadata sidecar
                        if metadata:
                            meta_path = export_metadata_sidecar(
                                csv_path, serial, integration_time, average_count,
                                sample, (float(wavelengths[0]), float(wavelengths[-1])),
                                len(wavelengths), device_info
                            )
                            exported_files.append(meta_path)
                            console.print(f"  ✓ Metadata: {meta_path.name}")

                    # JSON export
                    if format in ["json", "both"]:
                        json_path = out_dir / f"{base_filename}.json"
                        export_spectrum_json(
                            serial, wavelengths, intensities, json_path,
                            sample, integration_time, average_count,
                            device_info, include_metadata=True
                        )
                        exported_files.append(json_path)
                        console.print(f"  ✓ JSON: {json_path.name}")

                    acquisition_results.append({
                        'serial': serial,
                        'status': 'success',
                        'files': exported_files,
                        'pixels': len(intensities)
                    })

                console.print(f"  [green]✓ Complete[/]\n")
                logger.info(f"Successfully acquired spectrum from {serial}")

            except Exception as e:
                console.print(f"  [red]✗ Failed: {str(e)}[/]\n")
                logger.error(f"Failed to acquire from {serial}: {str(e)}")
                acquisition_results.append({
                    'serial': serial,
                    'status': 'failed',
                    'error': str(e)
                })
                continue

        # Export combined files if requested
        if combined and device_spectra_list:
            console.print("[bold]Creating combined multi-device files...[/]")
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            combined_base = f"{timestamp}_{sample}_combined"

            # Validate combine mode compatibility
            if combine_mode == "as-is":
                is_compatible, error_msg = validate_wavelength_compatibility(device_spectra_list)
                if not is_compatible:
                    console.print(f"[yellow]Warning: Devices not compatible for as-is mode: {error_msg}[/]")
                    console.print("[yellow]Falling back to stitch mode...[/]")
                    logger.warning(f"as-is mode validation failed: {error_msg}. Using stitch mode.")
                    combine_mode = "stitch"

            # Perform wavelength stitching
            try:
                if combine_mode == "as-is":
                    # Use first device's wavelengths without interpolation
                    unified_wavelengths = device_spectra_list[0]['wavelengths']
                    stitched_spectra = {d['serial']: d['intensities'] for d in device_spectra_list}
                    console.print(f"  ✓ Using as-is mode (no interpolation)")
                else:
                    # Stitch or interpolate mode
                    # Resample every device onto one uniform grid (NaN outside each device's range)
                    unified_wavelengths, stitched_spectra = interpolate_full_grid(
                        device_spectra_list, wavelength_spacing
                    )
                    console.print(f"  ✓ Wavelength stitching completed ({combine_mode} mode)")

                # Get coverage info for metadata
                coverage_info = get_wavelength_coverage_info(device_spectra_list)
                console.print(f"  ✓ Unified range: {coverage_info['global_range'][0]:.2f} - {coverage_info['global_range'][1]:.2f} nm")
                console.print(f"  ✓ Grid points: {len(unified_wavelengths)}")

            except Exception as e:
                console.print(f"[red]Error during wavelength stitching: {str(e)}[/]")
                logger.error(f"Wavelength stitching failed: {str(e)}")
                raise typer.Exit(4) from e

            # Combined CSV
            if format in ["csv", "both"]:
                combined_csv = out_dir / f"{combined_base}.csv"
                export_combined_csv(unified_wavelengths, stitched_spectra, combined_csv, sample)
                console.print(f"  ✓ Combined CSV: {combined_csv.name}")
                logger.info(f"Created combined CSV: {combined_csv}")

                # Combined metadata
                if metadata:
                    # Prepare device data for metadata
                    devices_metadata = [{
                        'serial': d['serial'],
                        'product_name': d.get('product_name'),
                        'integration_time': d['integration_time'],
                        'averaging': d['averaging'],
                        'wavelength_range': d['wavelength_range'],
                        'pixel_count': d['pixel_count']
                    } for d in device_spectra_list]

                    combined_meta = export_multi_device_metadata(
                        combined_csv, devices_metadata, sample,
                        stitching_params={
                            'mode': combine_mode,
                            'spacing': wavelength_spacing,
                            'unified_range': coverage_info['global_range'],
                            'grid_points': len(unified_wavelengths),
                            'overlaps': coverage_info.get('overlaps', []),
                            'gaps': coverage_info.get('gaps', [])
                        }
                    )
                    console.print(f"  ✓ Combined metadata: {combined_meta.name}")
                    logger.info(f"Created combined metadata: {combined_meta}")

            # Combined JSON (contains all devices' spectra)
            if format in ["json", "both"]:
                combined_json = out_dir / f"{combined_base}.json"
                # Create multi-device JSON structure
                multi_device_json = {
                    "metadata": {
                        "export_timestamp": datetime.now().isoformat(),
                        "easy_spec_version": EASY_SPEC_VERSION,
                        "cli_version": CLI_VERSION,
                        "format_version": "1.0",
                        "export_type": "multi_device_stitched",
                    },
                    "sample": {"sample_id": sample, "notes": None},
                    "stitching": {
                        "mode": combine_mode,
                        "wavelength_spacing_nm": wavelength_spacing,
                        "unified_range_nm": coverage_info['global_range'],
                        "grid_points": len(unified_wavelengths),
                        "overlaps": coverage_info.get('overlaps', []),
                        "gaps": coverage_info.get('gaps', [])
                    },
                    "devices": []
                }

                for dev_data in device_spectra_list:
                    serial = dev_data['serial']
                    multi_device_json["devices"].append({
                        "serial": serial,
                        "product_name": dev_data.get('product_name'),
                        "integration_time_us": dev_data['integration_time'],
                        "averaging": dev_data['averaging'],
                        "original_wavelength_range_nm": list(dev_data['wavelength_range']),
                        "original_pixel_count": dev_data['pixel_count'],
                        "stitched_spectrum": {
                            "wavelengths_nm": unified_wavelengths.tolist(),
                            "intensities_counts": [
                                None if np.isnan(v) else float(v)
                                for v in stitched_spectra[serial]
                            ]
                        }
                    })

                import json
                with open(combined_json, "w", encoding="utf-8") as f:
                    json.dump(multi_device_json, f, indent=2, ensure_ascii=False)
                console.print(f"  ✓ Combined JSON: {combined_json.name}")
                logger.info(f"Created combined JSON: {combined_json}")

            console.print()

        # Summary
        successful = sum(1 for r in acquisition_results if r['status'] == 'success')
        failed = sum(1 for r in acquisition_results if r['status'] == 'failed')

        console.print("[bold cyan]═══ Acquisition Summary ═══[/]")
        console.print(f"  Total devices: {len(target_devices)}")
        console.print(f"  [green]Successful: {successful}[/]")
        if failed > 0:
            console.print(f"  [red]Failed: {failed}[/]")
        console.print(f"  Output directory: {out_dir}")
        console.print()

        if failed > 0:
            console.print("[yellow]⚠ Some acquisitions failed. Check logs for details.[/]")
            logger.warning(f"Multi-acquire completed with {failed} failures")
            raise typer.Exit(2)
        else:
            console.print("[bold green]✓ All acquisitions completed successfully![/]\n")
            logger.info("Multi-acquire completed successfully")

    except typer.Exit:
        raise
    except (OptoskyConfigurationError, SpectrometerNotFoundError) as e:
        console.print(f"[red]Configuration error: {str(e)}[/]")
        logger.error(f"Multi-acquire configuration error: {str(e)}")
        raise typer.Exit(1) from e
    except Exception as e:
        console.print(f"[red]Error: {str(e)}[/]")
        logger.error(f"Multi-acquire unexpected error: {str(e)}")
        raise typer.Exit(4) from e


def export_combined_csv(
    wavelengths: np.ndarray,
    spectra_dict: dict[str, np.ndarray],
    output_path: Path,
    sample_name: str,
) -> Path:
    """
    Export combined multi-device spectrum data to CSV with NaN handling.

    NaN values (out-of-range wavelengths for a device) are exported as empty fields
    to maintain CSV compatibility and allow easy identification of valid ranges.

    Args:
        wavelengths: Common wavelength array
        spectra_dict: Dictionary mapping device serial to intensity array
        output_path: Output file path
        sample_name: Sample name for metadata

    Returns:
        Path to created CSV file
    """
    logger.info(f"Exporting combined spectrum to {output_path}")

    with open(output_path, "w", encoding="utf-8") as f:
        # Header with device serials
        header = "Wavelength(nm)," + ",".join([f"{serial}_Intensity(counts)" for serial in spectra_dict.keys()])
        f.write(header + "\n")

        # Data rows - handle NaN as empty field
        for i, wl in enumerate(wavelengths):
            row = f"{wl:.2f}"
            for serial in spectra_dict.keys():
                intensity = spectra_dict[serial][i]
                if np.isnan(intensity):
                    row += ","  # Empty field for NaN (out-of-range)
                else:
                    row += f",{intensity:.0f}"
            f.write(row + "\n")

    logger.info(f"Successfully exported combined data with {len(spectra_dict)} devices to {output_path}")
    return output_path


if __name__ == "__main__":
    app()
