"""
PyInstaller specification for XML to Excel Converter

This spec file configures PyInstaller to create a portable Windows executable.

Build commands:
  pyinstaller xml_excel.spec --clean --noconfirm
  pyinstaller xml_excel.spec --clean --noconfirm -y
"""

import sys
from pathlib import Path

# Get the source directory
src_dir = Path(__file__).parent / 'src' / 'xml_excel'

# PyInstaller analysis
a = Analysis(
    [str(Path(__file__).parent / 'src' / 'xml_excel' / '__main__.py')],
    pathex=[str(Path(__file__).parent / 'src')],
    binaries=[],
    datas=[
        (str(src_dir / 'templates'), 'xml_excel/templates'),
        (str(src_dir / 'static'), 'xml_excel/static'),
    ],
    hiddenimports=[
        'flask',
        'werkzeug',
        'jinja2',
        'click',
        'itsdangerous',
        'markupsafe',
        'pandas',
        'numpy',
        'openpyxl',
        'xmltodict',
        'xml.etree.ElementTree',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludedimports=['matplotlib', 'scipy', 'scikit-learn', 'tensorflow'],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=None,
    noarchive=False,
)

# Build PYZ
pyz = PYZ(a.pure, a.zipped_data, cipher=a.cipher)

# EXE configuration
exe_options = {
    'console': False,  # Hide console window
    'icon': None,       # Can add icon here: str(Path(__file__).parent / 'icon.ico')
    'target_arch': None,
    'codesign_identity': None,
    'entitlements_file': None,
}

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='XMLToExcelConverter',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)

# Collection (for dist folder)
coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='XMLToExcelConverter',
)
