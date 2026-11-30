"""
Core base class for shared state and methods related to Optosky Driver.dll.
"""

import os
import sys
from typing import Any

from cffi import FFI

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from easy_spec.util.get_optosky_dll_path import get_optosky_dll_path

ffi = FFI()

# CFFI type definitions
ffi.cdef("""
    // Basic types
    typedef unsigned char u8;
    typedef int ErrorFlag;
    
    // Spectrometer structures
    typedef struct {
        char serial[32];
    } device_descriptor;
    
    typedef struct {
        int length;
        device_descriptor descriptor[10];
    } spectrum_device_info;
    
    // Spectrum structure (from Driver_app.h)
    typedef struct {
        int* array;
        int valid_flag;
    } Spectrum;
    
    // Spectrum pointer typedef (matches header file)
    typedef Spectrum* Spectrumsp;
""")

def _decode_ffi_string(ffi_bytes) -> str:
    """Helper to safely decode CFFI string results."""
    if isinstance(ffi_bytes, bytes):
        return ffi_bytes.decode('utf-8', errors='ignore')
    else:
        return str(ffi_bytes)


# Export ffi and helper function for other modules
__all__ = ["CoreBase", "ffi", "_decode_ffi_string"]


class CoreBase:
    """
    Base class for providing shared state and methods related to Optosky 
    spectrometer driver.
    """

    __lib = ffi.dlopen(get_optosky_dll_path())


    @staticmethod
    def get_lib() -> Any:
        """
        Returns the library instance.
        
        Returns:
            Any: CFFI library instance
            
        Raises:
            RuntimeError: If DLL is not loaded
        """
        return CoreBase.__lib

    @staticmethod
    def is_dll_loaded() -> bool:
        """
        Returns the DLL loaded status.
        
        Returns:
            bool: True if DLL is loaded
        """
        return CoreBase.__lib is not None
