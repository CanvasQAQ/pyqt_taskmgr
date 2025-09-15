"""
Utility functions for Shell Task Manager
"""

import os
from .ansi_utils import ansi_to_html_py, parse_ansi, parse_ansi_only
from .system_output_redirector import SystemOutputRedirector, SystemMonitorConfig

def get_resource_path(relative_path):
    """Get absolute path to resource, works for dev and for PyInstaller"""
    base_path = os.path.dirname(os.path.dirname(__file__))
    return os.path.join(base_path, relative_path)

__all__ = [
    'ansi_to_html_py',
    'parse_ansi',
    'parse_ansi_only',
    'get_resource_path',
    'SystemOutputRedirector',
    'SystemMonitorConfig'
]