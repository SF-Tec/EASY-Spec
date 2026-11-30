"""
Core module for Optosky v2 (Pyvium-style).

Provides raw DLL interface functions organized by domain, exactly like Pyvium's
core module structure.
"""

from .advanced_functions import AdvancedFunctions
from .calibration_functions import CalibrationFunctions
from .constants import *
from .spectrometer_functions import SpectrometerFunctions
from .spectrum_functions import SpectrumFunctions


class Core(SpectrometerFunctions, SpectrumFunctions, CalibrationFunctions, AdvancedFunctions):
    """
    Unified core interface combining all DLL function groups.
    
    Follows Pyvium's pattern of multiple inheritance to combine:
    - SpectrometerFunctions: Discovery, connection, spectrometer info
    - SpectrumFunctions: Acquisition, timing, averaging  
    - CalibrationFunctions: Wavelength, pixels, data processing
    - AdvancedFunctions: Temperature, external trigger, GPIO
    
    This class provides direct access to all DLL functions with minimal
    validation. For user-friendly interfaces with validation, use the
    high-level EasySpec class (easy_spec.EasySpec).
    """
    pass
