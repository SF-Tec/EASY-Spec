"""
Utility to get Optosky Driver.dll path.
"""

import os
import shutil
from sys import maxsize


def get_optosky_dll_path() -> str:
    """Returns the path to the Optosky Driver.dll.
    
    Automatically selects 32-bit or 64-bit version based on Python architecture.
    
    Searches for the appropriate DLL in the following order:
    1. Environment variable OPTOSKY_DLL_PATH
    2. Same directory as this package
    3. Current working directory
    4. System PATH
    
    Returns:
        str: Full path to appropriate Driver.dll (32-bit or 64-bit)
        
    Raises:
        RuntimeError: If Driver.dll cannot be found in any location
    """
    # Determine DLL filename based on Python architecture
    if maxsize <= 2**32:
        dll_filename = "Driver0322_32.dll"  # 32-bit version
    else:
        dll_filename = "Driver.dll"         # 64-bit version

    # 1. Check environment variable first
    env_path = os.environ.get('OPTOSKY_DLL_PATH')
    if env_path:
        if os.path.isfile(env_path):
            return os.path.abspath(env_path)
        elif os.path.isdir(env_path):
            dll_path = os.path.join(env_path, dll_filename)
            if os.path.exists(dll_path):
                return os.path.abspath(dll_path)

    # 2. Check same directory as this package
    current_file = os.path.abspath(__file__)
    util_dir = os.path.dirname(current_file)
    package_dir = os.path.dirname(util_dir)

    package_dll_path = os.path.join(package_dir, dll_filename)
    if os.path.exists(package_dll_path):
        return os.path.abspath(package_dll_path)

    # 3. Check current working directory
    cwd_dll_path = os.path.join(os.getcwd(), dll_filename)
    if os.path.exists(cwd_dll_path):
        return os.path.abspath(cwd_dll_path)

    # 4. Search system PATH
    system_dll_path = shutil.which(dll_filename)
    if system_dll_path:
        return os.path.abspath(system_dll_path)

    # If not found anywhere, raise an error with helpful message
    architecture = "32-bit" if maxsize <= 2**32 else "64-bit"
    raise RuntimeError(
        f"Could not find {dll_filename} (Python {architecture}). Please ensure it's available in one of:\n"
        f"1. Set OPTOSKY_DLL_PATH environment variable\n"
        f"2. Place {dll_filename} in the package directory: {package_dir}\n"
        f"3. Place {dll_filename} in current working directory\n"
        f"4. Add {dll_filename} location to system PATH\n"
        f"\nNote: Using {dll_filename} for {architecture} Python"
    )
