"""
XML to Excel Converter

A Python package that converts multiple XML files to Excel with automatic schema grouping.
"""

__version__ = "1.0.0"
__author__ = "Leonardo Alves"

try:
    import sys
    from pathlib import Path
    
    # Ensure package can be imported regardless of working directory
    _package_dir = Path(__file__).parent
    if str(_package_dir) not in sys.path:
        sys.path.insert(0, str(_package_dir))
except Exception:
    pass
