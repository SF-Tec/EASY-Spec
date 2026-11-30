"""
Shared test fixtures and utilities for the EASY-Spec test suite.
This file provides common fixtures and utilities used across different test categories.
"""

import os
import sys
from collections.abc import Generator
from typing import Optional

import pytest

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from easy_spec.core import Core

# ========== SHARED FIXTURES ==========

@pytest.fixture(scope="session")
def core_instance() -> Core:
    """
    Shared Core instance for tests that need the core functionality.
    
    Returns:
        Core: Initialized core instance
    """
    return Core()


@pytest.fixture(scope="session")
def available_devices() -> list[str]:
    """
    Get list of available devices for device-dependent tests.
    
    Returns:
        list[str]: List of available device serial numbers
    """
    core = Core()
    devices = core.find_all_spectrometers()
    return devices


@pytest.fixture(scope="session")
def primary_device(available_devices: list[str]) -> Optional[str]:
    """
    Get the primary device for testing.
    
    Args:
        available_devices: List of available device serials
        
    Returns:
        Optional[str]: Primary device serial or None if no devices available
    """
    return available_devices[0] if available_devices else None


@pytest.fixture(scope="function")
def connected_device(primary_device: Optional[str]) -> Generator[Optional[str], None, None]:
    """
    Fixture that provides a connected device for testing.
    
    This fixture handles device connection and cleanup automatically.
    
    Args:
        primary_device: Primary device serial
        
    Yields:
        Optional[str]: Connected device serial or None if no device available
    """
    if not primary_device:
        yield None
        return

    core = Core()

    # Connect to device
    success = core.open_spectrometer_by_serial(primary_device)
    if not success:
        yield None
        return

    init_result = core.initialize_by_serial(primary_device)
    if init_result != 0:
        core.close_spectrometer_by_serial(primary_device)
        yield None
        return

    yield primary_device

    # Cleanup
    try:
        core.close_spectrometer_by_serial(primary_device)
    except Exception:
        pass  # Ignore cleanup errors


# ========== TEST CATEGORY MARKERS ==========

def pytest_configure(config: pytest.Config) -> None:
    """Configure custom pytest markers."""
    config.addinivalue_line(
        "markers", "unit: mark test as a unit test (fast, no hardware required)"
    )
    config.addinivalue_line(
        "markers", "integration: mark test as an integration test (requires hardware)"
    )
    config.addinivalue_line(
        "markers", "device: mark test as requiring a physical device"
    )
    config.addinivalue_line(
        "markers", "mock: mark test as using mocked hardware"
    )
    config.addinivalue_line(
        "markers", "e2e: mark test as an end-to-end test"
    )
    config.addinivalue_line(
        "markers", "slow: mark test as slow running"
    )


# ========== UTILITY FUNCTIONS ==========

def skip_if_no_device(available_devices: list[str]) -> None:
    """
    Skip test if no devices are available.
    
    Args:
        available_devices: List of available device serials
        
    Raises:
        pytest.skip: If no devices are available
    """
    if not available_devices:
        pytest.skip("No devices available for testing")


def get_test_device(available_devices: list[str]) -> str:
    """
    Get a test device, raising an error if none available.
    
    Args:
        available_devices: List of available device serials
        
    Returns:
        str: Device serial to use for testing
        
    Raises:
        RuntimeError: If no devices are available
    """
    if not available_devices:
        raise RuntimeError("No devices available for testing")
    return available_devices[0]


# ========== TEST DATA UTILITIES ==========

def create_mock_spectrum_data(size: int = 2048) -> list[int]:
    """
    Create mock spectrum data for testing.
    
    Args:
        size: Number of data points
        
    Returns:
        list[int]: Mock spectrum data
    """
    import random
    return [random.randint(0, 1000) for _ in range(size)]


def create_mock_wavelength_data(size: int = 2048) -> list[float]:
    """
    Create mock wavelength data for testing.
    
    Args:
        size: Number of wavelength points
        
    Returns:
        list[float]: Mock wavelength data in nanometers
    """
    start_wavelength = 200.0  # nm
    end_wavelength = 1100.0   # nm
    step = (end_wavelength - start_wavelength) / (size - 1)

    return [start_wavelength + i * step for i in range(size)]
