"""
EASY-Spec - Simple validation layer for Optosky spectrometer API.

Provides validated wrapper functions around the core DLL interface.
Each function includes parameter validation and better error handling.
"""

# Import all validated functions and classes
# Import convenience functions
from .advanced import Advanced
from .calibration import Calibration
from .spectrometer import Spectrometer, managed_spectrometer
from .spectrum import Spectrum


class EasySpec(Advanced, Calibration, Spectrometer, Spectrum):
    """
    EasySpec class combining all validated functions and classes.
    """
    pass


