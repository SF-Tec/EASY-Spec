"""
Constants from Driver_app.h for Optosky spectrometer API.
Exposes all C macros and defines as Python constants for 1:1 mapping.
"""

# ========== ERROR FLAGS ==========
# Initialization return status flags
INIT_SUCCESS = 0
THREAD_ERRORFLAG = 0x01
GAIT_ERRORFLAG = 0x02
RSCFS_ERRORFLAG = 0x04
RLCFS_ERRORFLAG = 0x08
RWCFS_ERRORFLAG = 0x10
RDCFS_ERRORFLAG = 0x20

# ========== SPECTRUM DATA FLAGS ==========
# When the spectral data is ready to be collected, return marks are completed
SPECTRUMDATA_READY = 1
SPECTRUMDATA_VALID = 1
SPECTRUMDATA_INVALID = 0

# ========== MESSAGE CONSTANTS ==========
# The basis point of message number (the query mark bit can be used to determine
# whether the collection is completed or not, or the message can be received)
ON_SPECTRUM_MSG_BASE = 0x700  # WM_USER + 700
ON_SPECTRUM_RECEIVEDATA = ON_SPECTRUM_MSG_BASE + 0

# ========== TYPE DEFINITIONS ==========
# Basic types (matching Driver_app.h)
# Note: These are for reference only - CFFI handles the actual C types
U8_TYPE = "unsigned char"
U16_TYPE = "unsigned short int"
U32_TYPE = "unsigned long int"
ERROR_FLAG_TYPE = "int"

# ========== ARRAY SIZES ==========
# Maximum spectrum size (from core_base.py)
MAX_SPECTRUM_SIZE = 4096

# ========== BUFFER SIZES ==========
# Standard buffer sizes for string data
PRODUCT_INFO_BUFFER_SIZE = 32
SERIAL_BUFFER_SIZE = 32

# ========== ERROR CODE MAPPINGS ==========
# Dictionary mapping error codes to descriptive names
ERROR_CODES = {
    INIT_SUCCESS: "INIT_SUCCESS",
    THREAD_ERRORFLAG: "THREAD_ERRORFLAG",
    GAIT_ERRORFLAG: "GAIT_ERRORFLAG",
    RSCFS_ERRORFLAG: "RSCFS_ERRORFLAG",
    RLCFS_ERRORFLAG: "RLCFS_ERRORFLAG",
    RWCFS_ERRORFLAG: "RWCFS_ERRORFLAG",
    RDCFS_ERRORFLAG: "RDCFS_ERRORFLAG"
}

# ========== SPECTRUM STATUS MAPPINGS ==========
SPECTRUM_STATUS_CODES = {
    SPECTRUMDATA_READY: "SPECTRUMDATA_READY",
    SPECTRUMDATA_VALID: "SPECTRUMDATA_VALID",
    SPECTRUMDATA_INVALID: "SPECTRUMDATA_INVALID"
}

def get_error_name(error_code: int) -> str:
    """Get descriptive name for error code."""
    return ERROR_CODES.get(error_code, f"UNKNOWN_ERROR_{error_code}")

def get_spectrum_status_name(status_code: int) -> str:
    """Get descriptive name for spectrum status code."""
    return SPECTRUM_STATUS_CODES.get(status_code, f"UNKNOWN_STATUS_{status_code}")

def is_init_success(error_code: int) -> bool:
    """Check if initialization was successful."""
    return error_code == INIT_SUCCESS

def is_spectrum_valid(status_code: int) -> bool:
    """Check if spectrum data is valid."""
    return status_code == SPECTRUMDATA_VALID

def is_spectrum_ready(status_code: int) -> bool:
    """Check if spectrum data is ready."""
    return status_code == SPECTRUMDATA_READY
