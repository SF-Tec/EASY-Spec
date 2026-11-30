"""
Spectrum acquisition functions with input validation and type conversion.

Simple wrapper functions around core spectrum functions with input validation
and type conversion. Trusts DLL outputs and lets hardware errors bubble up.
"""

from typing import List

from easy_spec.core import Core
from easy_spec.errors import (
    SpectrumReadError,
)

from . import verifiers as verify


class Spectrum:
    """
    Spectrum acquisition functions with input validation and type conversion.
    
    Provides wrapper functions around core spectrum functions with input validation.
    Trusts DLL outputs and lets hardware errors bubble up naturally.
    """

    @staticmethod
    def set_integration_time(serial: str, integration_time: int) -> None:
        """
        Set integration time with input validation and state verification.
        
        Args:
            serial: Spectrometer serial number
            integration_time: Integration time in microseconds
            
        Raises:
            OptoskyConfigurationError: If serial number is invalid or device not ready
            IntegrationTimeError: If integration time is invalid
        """
        verified_serial = verify.verify_device_open_and_initialized(serial)
        verified_time = verify.verify_integration_time(integration_time)

        # Trust the DLL - let hardware errors bubble up
        Core.set_integration_time_by_serial(verified_serial, verified_time)

    @staticmethod
    def get_integration_time(serial: str) -> int:
        """
        Get current integration time.
        
        Args:
            serial: Spectrometer serial number
            
        Returns:
            Current integration time in microseconds
            
        Raises:
            OptoskyConfigurationError: If serial number is invalid or device not ready
        """
        verified_serial = verify.verify_device_open_and_initialized(serial)

        # Trust the DLL - let hardware errors bubble up
        return Core.get_actual_integration_time_by_serial(verified_serial)

    @staticmethod
    def get_integration_time_limits(serial: str) -> tuple[int, int]:
        """
        Get integration time limits.
        
        Args:
            serial: Spectrometer serial number
            
        Returns:
            Tuple of (min_time, max_time) in microseconds
            
        Raises:
            OptoskyConfigurationError: If serial number is invalid or device not ready
        """
        verified_serial = verify.verify_device_open_and_initialized(serial)

        # Trust the DLL - let hardware errors bubble up
        min_time = Core.get_integration_time_minimum_by_serial(verified_serial)
        max_time = Core.get_integration_time_maximum_by_serial(verified_serial)

        return (min_time, max_time)

    @staticmethod
    def acquire_spectrum(serial: str, integration_time: int,
                        array_size: int = 2048, average_count: int = 1) -> List[float]:
        """
        Acquire spectrum with input validation and state verification.
        
        Follows the exact same flow as the original working implementation:
        1. Set averaging
        2. Clear spectrum ready flag
        3. Start acquisition
        4. Wait for ready flag
        5. Read spectrum data
        
        Args:
            serial: Spectrometer serial number
            integration_time: Integration time in microseconds
            array_size: Number of spectrum points to read
            average_count: Number of spectra to average
            
        Returns:
            List of spectrum intensity values
            
        Raises:
            OptoskyConfigurationError: If parameters are invalid or device not ready
            IntegrationTimeError: If integration time is invalid
        """
        verified_serial = verify.verify_device_open_and_initialized(serial)
        verified_time = verify.verify_integration_time(integration_time)
        verified_size = verify.verify_array_size(array_size)
        verified_count = verify.verify_averaging_count(average_count)

        if average_count == 1:
            # Single acquisition - follow exact original flow
            # Step 1: Set averaging (even for single acquisition, this is required)
            Core.set_average_by_serial(verified_serial, 1)

            # Step 2: Clear the ready flag (CRITICAL STEP!)
            Core.clear_spectrum_ready_flag_by_serial(verified_serial)

            # Step 3: Start spectrum acquisition
            Core.get_spectrum_by_serial(verified_serial, verified_time)

            # Step 4: Wait for ready flag (exact same as original)
            import time
            result = 0
            while result == 0:
                result = Core.get_spectrum_ready_flag_by_serial(verified_serial)
                if result == 0:
                    time.sleep(0.01)  # 10ms delay between checks

            # Step 5: Read spectrum data
            spectrum = Core.read_spectrum_by_serial(verified_serial, verified_size)

            # Handle None return from DLL
            if spectrum is None:
                raise SpectrumReadError(f"Failed to read spectrum data from spectrometer '{verified_serial}'")

            # Simple type conversion, no validation
            return verify.convert_spectrum_data(spectrum)
        else:
            # Try averaging, but fall back to single acquisition if it fails
            try:
                return Spectrum._average_spectra(verified_serial, verified_time, verified_size, verified_count)
            except Exception as e:
                print(f"Warning: Averaging failed ({e}), falling back to single acquisition")
                # Fall back to single acquisition
                try:
                    # Use the same single acquisition flow as above
                    Core.set_average_by_serial(verified_serial, 1)
                    Core.clear_spectrum_ready_flag_by_serial(verified_serial)
                    Core.get_spectrum_by_serial(verified_serial, verified_time)

                    import time
                    result = 0
                    while result == 0:
                        result = Core.get_spectrum_ready_flag_by_serial(verified_serial)
                        if result == 0:
                            time.sleep(0.01)  # 10ms delay between checks

                    spectrum = Core.read_spectrum_by_serial(verified_serial, verified_size)

                    # Handle None return from DLL
                    if spectrum is None:
                        raise SpectrumReadError(f"Failed to read spectrum data from spectrometer '{verified_serial}' (fallback after averaging failed: {e})")

                    # Simple type conversion, no validation
                    return verify.convert_spectrum_data(spectrum)
                except Exception as fallback_error:
                    # Preserve original error context
                    raise type(fallback_error)(f"{fallback_error} (original averaging error: {e})")

    @staticmethod
    def acquire_dark_spectrum(serial: str, integration_time: int,
                             array_size: int = 2048, average_count: int = 1) -> List[float]:
        """
        Acquire dark spectrum with input validation and state verification.
        
        Follows the exact same flow as the original working implementation:
        1. Set averaging
        2. Clear spectrum ready flag
        3. Start dark acquisition
        4. Wait for ready flag
        5. Read spectrum data
        
        Args:
            serial: Spectrometer serial number
            integration_time: Integration time in microseconds
            array_size: Number of spectrum points to read
            average_count: Number of spectra to average
            
        Returns:
            List of dark spectrum intensity values
            
        Raises:
            OptoskyConfigurationError: If parameters are invalid or device not ready
            IntegrationTimeError: If integration time is invalid
        """
        verified_serial = verify.verify_device_open_and_initialized(serial)
        verified_time = verify.verify_integration_time(integration_time)
        verified_size = verify.verify_array_size(array_size)
        verified_count = verify.verify_averaging_count(average_count)

        if average_count == 1:
            # Single acquisition - follow exact original flow
            # Step 1: Set averaging (even for single acquisition, this is required)
            Core.set_average_by_serial(verified_serial, 1)

            # Step 2: Clear the ready flag (CRITICAL STEP!)
            Core.clear_spectrum_ready_flag_by_serial(verified_serial)

            # Step 3: Start dark spectrum acquisition
            Core.get_dark_spectrum_by_serial(verified_serial, verified_time)

            # Step 4: Wait for ready flag (exact same as original)
            import time
            result = 0
            while result == 0:
                result = Core.get_spectrum_ready_flag_by_serial(verified_serial)
                if result == 0:
                    time.sleep(0.01)  # 10ms delay between checks

            # Step 5: Read spectrum data
            spectrum = Core.read_spectrum_by_serial(verified_serial, verified_size)

            # Handle None return from DLL
            if spectrum is None:
                raise SpectrumReadError(f"Failed to read dark spectrum data from spectrometer '{verified_serial}'")

            # Simple type conversion, no validation
            return verify.convert_spectrum_data(spectrum)
        else:
            # Try averaging, but fall back to single acquisition if it fails
            try:
                return Spectrum._average_dark_spectra(verified_serial, verified_time, verified_size, verified_count)
            except Exception as e:
                print(f"Warning: Dark spectrum averaging failed ({e}), falling back to single acquisition")
                # Fall back to single acquisition
                try:
                    # Use the same single acquisition flow as above
                    Core.set_average_by_serial(verified_serial, 1)
                    Core.clear_spectrum_ready_flag_by_serial(verified_serial)
                    Core.get_dark_spectrum_by_serial(verified_serial, verified_time)

                    import time
                    result = 0
                    while result == 0:
                        result = Core.get_spectrum_ready_flag_by_serial(verified_serial)
                        if result == 0:
                            time.sleep(0.01)  # 10ms delay between checks

                    spectrum = Core.read_spectrum_by_serial(verified_serial, verified_size)

                    # Handle None return from DLL
                    if spectrum is None:
                        raise SpectrumReadError(f"Failed to read dark spectrum data from spectrometer '{verified_serial}' (fallback after averaging failed: {e})")

                    # Simple type conversion, no validation
                    return verify.convert_spectrum_data(spectrum)
                except Exception as fallback_error:
                    # Preserve original error context
                    raise type(fallback_error)(f"{fallback_error} (original averaging error: {e})")

    @staticmethod
    def _average_spectra(serial: str, integration_time: int,
                        array_size: int, count: int) -> List[float]:
        """Helper function to average multiple spectra."""
        accumulated = [0.0] * array_size

        for i in range(count):
            # Follow the exact same flow as single acquisition for each spectrum
            # Step 1: Set averaging
            Core.set_average_by_serial(serial, 1)

            # Step 2: Clear the ready flag
            Core.clear_spectrum_ready_flag_by_serial(serial)

            # Step 3: Start spectrum acquisition
            Core.get_spectrum_by_serial(serial, integration_time)

            # Step 4: Wait for ready flag
            import time
            result = 0
            while result == 0:
                result = Core.get_spectrum_ready_flag_by_serial(serial)
                if result == 0:
                    time.sleep(0.01)  # 10ms delay between checks

            # Step 5: Read spectrum data
            spectrum = Core.read_spectrum_by_serial(serial, array_size)

            # Handle None return from DLL
            if spectrum is None:
                raise SpectrumReadError(f"Failed to read spectrum data during averaging for spectrometer '{serial}' (attempt {i+1}/{count})")

            # Trust the DLL - let hardware errors bubble up
            if len(spectrum) != array_size:
                raise SpectrumReadError(f"Spectrum data length mismatch: expected {array_size}, got {len(spectrum)}")

            # Accumulate values
            for j, val in enumerate(spectrum):
                accumulated[j] += val

        return [val / count for val in accumulated]

    @staticmethod
    def _average_dark_spectra(serial: str, integration_time: int,
                             array_size: int, count: int) -> List[float]:
        """Helper function to average multiple dark spectra."""
        accumulated = [0.0] * array_size

        for i in range(count):
            # Follow the exact same flow as single dark acquisition for each spectrum
            # Step 1: Set averaging
            Core.set_average_by_serial(serial, 1)

            # Step 2: Clear the ready flag
            Core.clear_spectrum_ready_flag_by_serial(serial)

            # Step 3: Start dark spectrum acquisition
            Core.get_dark_spectrum_by_serial(serial, integration_time)

            # Step 4: Wait for ready flag
            import time
            result = 0
            while result == 0:
                result = Core.get_spectrum_ready_flag_by_serial(serial)
                if result == 0:
                    time.sleep(0.01)  # 10ms delay between checks

            # Step 5: Read spectrum data
            spectrum = Core.read_spectrum_by_serial(serial, array_size)

            # Handle None return from DLL
            if spectrum is None:
                raise SpectrumReadError(f"Failed to read dark spectrum data during averaging for spectrometer '{serial}' (attempt {i+1}/{count})")

            # Trust the DLL - let hardware errors bubble up
            if len(spectrum) != array_size:
                raise SpectrumReadError(f"Dark spectrum data length mismatch: expected {array_size}, got {len(spectrum)}")

            # Accumulate values
            for j, val in enumerate(spectrum):
                accumulated[j] += val

        return [val / count for val in accumulated]

    @staticmethod
    def average_spectra(spectra: List[List[float]]) -> List[float]:
        """
        Average multiple spectra.
        
        Args:
            spectra: List of spectrum data lists
            
        Returns:
            Averaged spectrum data
            
        Raises:
            SpectrumReadError: If spectra are invalid or empty
        """
        if not spectra:
            raise SpectrumReadError("No spectra provided for averaging")

        if len(spectra) == 1:
            return spectra[0]

        # Verify all spectra have the same length
        length = len(spectra[0])
        for i, spectrum in enumerate(spectra):
            if len(spectrum) != length:
                raise SpectrumReadError(f"Spectrum {i} has different length ({len(spectrum)}) than first spectrum ({length})")

        # Average the spectra
        averaged = [0.0] * length
        for spectrum in spectra:
            for i, val in enumerate(spectrum):
                averaged[i] += val

        return [val / len(spectra) for val in averaged]



