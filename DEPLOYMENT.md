# Windows Deployment & Build Guide

Complete guide for building, packaging, and distributing the XML to Excel Converter as a portable Windows executable.

---

## Table of Contents

1. [Development Setup](#development-setup)
2. [Building the Executable](#building-the-executable)
3. [Package Structure](#package-structure)
4. [Distribution](#distribution)
5. [Technical Architecture](#technical-architecture)
6. [Troubleshooting](#troubleshooting)

---

## Development Setup

### Prerequisites

- **Windows 10/11** (64-bit)
- **Python 3.9+** (download from [python.org](https://www.python.org/downloads/))
- **Git** (optional, for version control)

### Step 1: Clone/Download the Project

```bash
# Using git
git clone https://github.com/yourusername/xml-excel-converter.git
cd xml-excel-converter

# Or download and extract ZIP
# Then navigate to the folder
```

### Step 2: Create Virtual Environment (Recommended)

```bash
# Create virtual environment
python -m venv venv

# Activate it
venv\Scripts\activate

# On PowerShell:
venv\Scripts\Activate.ps1
```

### Step 3: Install Dependencies

```bash
# Install all dependencies including build tools
pip install -r requirements.txt
pip install pyinstaller

# Or install from development dependencies
pip install .[dev]
```

### Step 4: Verify Installation

```bash
# Test imports
python -c "import flask; import pandas; import openpyxl; import xmltodict; print('All dependencies OK')"

# Test the application
python -m xml_excel
```

The browser should open to `http://127.0.0.1:5000`.

---

## Building the Executable

### Quick Build

```bash
# Simple build
python build_exe.py

# Build and create ZIP
python build_exe.py --zip

# Clean rebuild
python build_exe.py --clean --zip
```

### What Gets Built

```
dist/
└── XMLToExcelConverter/
    ├── XMLToExcelConverter.exe (main executable)
    ├── python310.dll (Python runtime)
    ├── _internal/ (libraries)
    │   ├── flask/
    │   ├── pandas/
    │   ├── openpyxl/
    │   ├── xmltodict/
    │   └── ... (other dependencies)
    └── ... (other support files)

windows_release/
└── XMLToExcelConverter.zip (portable archive)
```

### Manual Build (Advanced)

If using `build_exe.py` doesn't work:

```bash
# Run PyInstaller directly
pyinstaller xml_excel.spec --clean --noconfirm

# Output is in dist/XMLToExcelConverter/
```

---

## Package Structure

### Source Layout

```
xml_excel/
└── src/
    └── xml_excel/
        ├── __init__.py          # Package init
        ├── __main__.py          # Entry point (launches browser + server)
        │
        ├── web/                 # Web application
        │   ├── __init__.py
        │   ├── app.py          # Flask app factory
        │   └── routes.py       # API endpoints
        │
        ├── services/           # Business logic
        │   ├── __init__.py
        │   ├── parser.py       # XML parsing
        │   └── grouper.py      # Schema grouping
        │
        ├── export/             # Excel generation
        │   ├── __init__.py
        │   └── __init__.py     # Excel export logic
        │
        ├── templates/
        │   └── index.html      # Web UI
        │
        └── static/
            ├── style.css       # Styling
            └── script.js       # Client logic
```

### Key Files

| File | Purpose |
|------|---------|
| `src/xml_excel/__main__.py` | Entry point - starts Flask and opens browser |
| `xml_excel.spec` | PyInstaller configuration |
| `build_exe.py` | Build automation script |
| `setup.py` | setuptools configuration |
| `pyproject.toml` | Project metadata |
| `requirements.txt` | Python dependencies |

---

## Distribution

### For End Users

#### Method 1: ZIP Archive (Recommended)

```bash
# Build and create ZIP
python build_exe.py --zip

# Output: windows_release/XMLToExcelConverter.zip

# Share this file - it's self-contained and portable
```

**Instructions for users**:
1. Download `XMLToExcelConverter.zip`
2. Extract to desired location
3. Double-click `XMLToExcelConverter.exe`
4. Browser opens automatically

#### Method 2: Folder Distribution

```bash
# Build without ZIP
python build_exe.py

# Output: dist/XMLToExcelConverter/
# Copy entire folder to distribution
```

#### Method 3: Single File (Advanced)

If you need a single `.exe` instead of a folder:

**Edit `xml_excel.spec`** and change:

```python
# From COLLECT (creates folder)
# coll = COLLECT(...)

# To EXE (single file, slower startup)
# exe = EXE(...)  # with all binaries and data inline
```

Then rebuild:

```bash
python build_exe.py --clean
```

### Distribution Checklist

- ✓ Test on clean Windows system
- ✓ Test from USB drive
- ✓ Test on different Windows versions (10, 11)
- ✓ Test with antivirus enabled
- ✓ Test with limited user account
- ✓ Verify temporary files cleanup
- ✓ Create documentation
- ✓ Include LICENSE file

---

## Technical Architecture

### How the Portable Version Works

```
User double-clicks XMLToExcelConverter.exe
        ↓
PyInstaller bootloader extracts bundle to %TEMP%
        ↓
Python interpreter initializes (__main__.py runs)
        ↓
__main__.py finds free port (5000+) and creates Flask app
        ↓
__main__.py opens default browser to http://127.0.0.1:5000
        ↓
User interacts with web UI
        ↓
Files uploaded, processed, Excel created
        ↓
User closes app (browser or console window)
        ↓
Flask server stops, temporary files cleaned
```

### Why Portable?

**No Registry Usage**
- Flask stores config in memory
- Secret key generated at runtime
- No Windows registry access

**No System-Wide Installation**
- All files in application folder
- No changes to `Program Files`
- No `AppData` modifications (except temp)

**Truly Portable**
- Move folder = instant portability
- Works on USB, network drives
- Works without admin rights
- Works offline (no internet needed)

### File I/O Locations

| Purpose | Location | Accessible |
|---------|----------|-----------|
| XML uploads | `%LOCALAPPDATA%/.xml_excel_temp/` | User-writable |
| Excel downloads | `%USERPROFILE%/Downloads/` | User-writable |
| Runtime temp | `%TEMP%/xml_excel_*/` | System cleanup |
| Config | In-memory only | Not persisted |

---

## Running from Source vs. Compiled

### From Source

```bash
# Install in development mode
pip install -e .

# Run directly
python -m xml_excel

# Or using entry point (after installation)
xml-excel
```

**Advantages**:
- Faster startup (no extraction)
- Easier to debug
- Update by pulling changes

**Disadvantages**:
- Requires Python installed
- Requires dependencies installed
- Users need technical setup

### Compiled Executable

```bash
# After building
dist/XMLToExcelConverter/XMLToExcelConverter.exe
```

**Advantages**:
- No Python installation needed
- No dependency installation needed
- Single folder - truly portable
- Easy to distribute

**Disadvantages**:
- Larger file size (~200MB)
- Slower first startup (extraction)
- Requires rebuild to update

---

## Customization

### Change Application Name

Edit `xml_excel.spec`:

```python
exe = EXE(
    ...
    name='YourAppName',  # Change here
    ...
)
```

### Add Application Icon

1. Create or download `.ico` file
2. Edit `xml_excel.spec`:

```python
exe = EXE(
    ...
    icon='path/to/icon.ico',  # Add this
    ...
)
```

### Change Default Port

Edit `src/xml_excel/__main__.py`:

```python
port = find_free_port(host='127.0.0.1', start_port=8080)  # Change 5000 to 8080
```

### Show/Hide Console Window

Edit `xml_excel.spec`:

```python
exe = EXE(
    ...
    console=True,  # True to show, False to hide
    ...
)
```

---

## Troubleshooting

### Build Issues

#### "pyinstaller not found"
```bash
pip install pyinstaller
```

#### "No module named 'flask'" during build
```bash
# Ensure all dependencies are installed
pip install -r requirements.txt
```

#### Build fails with long path error
- Windows has ~260 character path limit
- Move project to shorter path: `C:\projects\xml_excel`

#### Spec file not found
```bash
# Ensure you're in project root
cd path/to/xml_excel
python build_exe.py
```

### Runtime Issues

#### "Port 5000 already in use"
- App automatically tries next port
- Check console for actual port used

#### Browser doesn't open
- Manually visit `http://127.0.0.1:5000`
- Check if Python is finding the browser

#### File upload fails
- Check disk space
- Check `%LOCALAPPDATA%/.xml_excel_temp/` is writable
- Try smaller files first

#### Antivirus blocks execution
- Common with PyInstaller (false positive)
- See [PyInstaller Antivirus Information](https://github.com/pyinstaller/pyinstaller/issues/4611)
- Add to whitelist or report to vendor

### Size Issues

#### Executable is very large
- Normal for Python + all libraries (~200MB)
- Compressed ZIP is much smaller
- UPX can reduce size further (if available)

#### Reduce size (optional)
Edit `xml_excel.spec`:

```python
exe = EXE(
    ...
    upx=True,  # Use UPX compression if available
    ...
)
```

---

## Version Management

### Building a Release

```bash
# Update version in:
# - setup.py
# - pyproject.toml
# - src/xml_excel/__init__.py

# Rebuild
python build_exe.py --clean --zip

# Output is in windows_release/
```

### Release Notes Example

```
v1.0.0 - Initial Release
- XML parsing with nested flattening
- Automatic schema grouping
- Excel export with formatting
- Portable Windows executable
- No installation required
```

---

## Advanced Builds

### GitHub Actions CI/CD (Optional)

Create `.github/workflows/build.yml`:

```yaml
name: Build Windows Executable

on: [push, pull_request]

jobs:
  build:
    runs-on: windows-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-python@v4
        with:
          python-version: '3.10'
      - run: pip install -r requirements.txt
      - run: python build_exe.py --zip
      - uses: actions/upload-artifact@v3
        with:
          name: XMLToExcelConverter
          path: windows_release/
```

### Code Signing (Enterprise)

For enterprise distribution:

```ps1
# Sign executable
$cert = Get-ChildItem Cert:\CurrentUser\My -CodeSigningCert
$timestamp = "http://timestamp.verisign.com/scripts/timstamp.dll"
Set-AuthenticodeSignature -FilePath XMLToExcelConverter.exe -Certificate $cert -TimestampServer $timestamp
```

---

## Resources

- [PyInstaller Documentation](https://pyinstaller.org/)
- [setuptools Documentation](https://setuptools.pypa.io/)
- [Python.org Windows Downloads](https://www.python.org/downloads/windows/)
- [VirusTotal](https://www.virustotal.com/) (for malware scanning)

---

## Support

For issues or questions:
1. Check `README_WINDOWS.md` (end-user guide)
2. Review troubleshooting section above
3. Check application logs in console window
4. Report issues with system details and error messages

---

**Last Updated**: February 9, 2026

**Version**: 1.0.0
