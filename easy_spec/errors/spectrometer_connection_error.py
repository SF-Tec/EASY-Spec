"""
Spectrometer connection errors for Optosky spectrometers.
"""



class SpectrometerOpenError(Exception):
    """Raised when opening a spectrometer fails."""

    def __init__(self, serial_number: str = ""):
        if serial_number:
            message = f"Failed to open spectrometer '{serial_number}'. Check USB connection and spectrometer availability."
        else:
            message = "Failed to open spectrometer. Check USB connection and ensure spectrometer is not in use."
        super().__init__(message)
        self.serial_number = serial_number


class SpectrometerCloseError(Exception):
    """Raised when closing a spectrometer fails."""

    def __init__(self, serial_number: str = ""):
        if serial_number:
            message = f"Failed to close spectrometer '{serial_number}'. Spectrometer may be in an unstable state."
        else:
            message = "Failed to close spectrometer. Spectrometer may be in an unstable state."
        super().__init__(message)
        self.serial_number = serial_number


class SpectrometerInitializationError(Exception):
    """Raised when spectrometer initialization fails."""

    def __init__(self, serial_number: str = "", error_flag: int = 0):
        if serial_number:
            message = f"Failed to initialize spectrometer '{serial_number}'"
        else:
            message = "Failed to initialize spectrometer"

        if error_flag:
            error_details = []
            if error_flag & 0x01:
                error_details.append("Thread error")
            if error_flag & 0x02:
                error_details.append("GAIT error")
            if error_flag & 0x04:
                error_details.append("RSCFS error")
            if error_flag & 0x08:
                error_details.append("RLCFS error")
            if error_flag & 0x10:
                error_details.append("RWCFS error")
            if error_flag & 0x20:
                error_details.append("RDCFS error")

            if error_details:
                message += f". Error flags: {', '.join(error_details)} (0x{error_flag:02X})"

        super().__init__(message)
        self.serial_number = serial_number
        self.error_flag = error_flag
