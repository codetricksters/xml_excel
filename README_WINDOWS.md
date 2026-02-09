# XML to Excel Converter - Windows Deployment Guide

## Overview

This guide explains how to run the portable Windows version of the XML to Excel Converter application.

---

## Quick Start (End Users)

### Running the Portable Executable

1. **Extract the application folder**
   - Download and extract `XMLToExcelConverter.zip` to any location
   - No installation needed!

2. **Run the application**
   - Double-click `XMLToExcelConverter.exe`
   - The application opens in your default browser
   - A black console window may appear - this is normal

3. **Use the web interface**
   - Upload XML files
   - Click "Convert to Excel"
   - Excel file downloads automatically

4. **Close the application**
   - Close the browser tab (optional)
   - Close the black console window
   - Or stop it from the system tray (if visible)

---

## System Requirements

- **Windows**: Windows 10/11 (64-bit or 32-bit)
- **Memory**: 512MB RAM minimum (1GB+ recommended)
- **Disk Space**: ~200MB for the application
- **Network**: Localhost only (no internet required)
- **Admin Rights**: NOT required
- **Installation**: NOT required

---

## Features of the Portable Version

✅ **Zero Installation**
- No installer or setup wizard
- Works from USB drives, SD cards, network drives
- No changes to Windows registry
- No modifications to system files

✅ **Portable**
- Move the folder anywhere
- Works on all Windows versions
- Works offline (no internet needed)
- Works from read-only media

✅ **Clean**
- No temporary files left behind (except user downloads)
- No environment variables modified
- No system PATH changes
- No hidden configuration files

✅ **Secure**
- Server binds only to 127.0.0.1 (no network exposure)
- No external internet connections
- No telemetry or tracking
- No data sent to external servers

---

## Where Files Are Stored

### Generated Excel Files
- **Location**: Your browser's default download folder
  - Typically: `C:\Users\YourName\Downloads\`
  - Filename: `output_YYYYMMDD_HHMMSS.xlsx`

### Temporary Files
- **Location**: `C:\Users\YourName\.xml_excel_temp\`
- **Purpose**: Upload staging area
- **Cleanup**: Automatically removed per session

### Application Folder
- **Location**: Wherever you extracted the ZIP
- **Contains**:
  - `XMLToExcelConverter.exe` (the main application)
  - `python310.dll` (Python runtime)
  - `_internal/` (library files)
  - Other support files

---

## Antivirus/Security Warnings

### About PyInstaller False Positives

The executable is created using **PyInstaller**, which bundles Python and all dependencies into a single file. Some antivirus software may incorrectly flag PyInstaller-generated executables as suspicious because:

1. They contain embedded Python code
2. They extract files to temporary directories
3. They execute Python bytecode at runtime

**This is a known issue** - see [PyInstaller on GitHub](https://github.com/pyinstaller/pyinstaller).

### Verification

If you're concerned:

1. **Scan the original ZIP/EXE**
   - Use [VirusTotal](https://www.virustotal.com/)
   - Upload the file for multi-engine scanning

2. **Extract from trusted source**
   - Download only from official releases
   - Verify checksums if provided

3. **Review the source code**
   - Code is available on GitHub
   - Open source and auditable

---

## Troubleshooting

### Problem: Browser doesn't open automatically

**Solution**: Manually navigate to `http://127.0.0.1:5000`

### Problem: "Port 5000 already in use" error

**Solution**: The app will automatically try next available port (5000, 5001, 5002...)
- Check the console window for the actual port

### Problem: Excel file downloads as corrupted

**Solutions**:
1. Close the application completely
2. Delete temporary files: `C:\Users\YourName\.xml_excel_temp\`
3. Restart the application
4. Try again

### Problem: XML parsing fails on valid files

**Check**:
1. File is valid UTF-8 XML (BOM may cause issues)
2. File is less than 10MB
3. XML has proper structure (valid root element)

### Problem: Application crashes on startup

**Solution**:
1. Check if antivirus is blocking file access
2. Ensure read/write permissions on the folder
3. Try running from different location
4. Reinstall from fresh ZIP

### Problem: Large file uploads hang

**Note**: Maximum is ~200MB total upload
- Try smaller batches (e.g., 50 files at a time)
- Check available disk space
- Ensure stable connection

---

## Advanced Usage

### Running from Network Drive

✅ **Supported**: Portable version works from network locations
- UNC path: `\\computer\share\XMLToExcelConverter\XMLToExcelConverter.exe`
- Performance may be slower due to network latency

### Running from USB Drive

✅ **Supported**: Perfect for portable use
- No changes to host system
- Works on any Windows computer
- All temporary files stored locally

### Custom Port (Advanced)

To use the app on a specific port, edit a batch file wrapper:

**`run_custom_port.bat`**:
```batch
@echo off
cd /d "%~dp0"
set FLASK_PORT=8080
XMLToExcelConverter.exe
```

---

## Building from Source

### Prerequisites

```bash
# Python 3.9+ with pip
python --version

# Install build dependencies
pip install -r requirements.txt
pip install pyinstaller
```

### Build Steps

```bash
# From project root
python build_exe.py

# Or with options
python build_exe.py --clean        # Clean before building
python build_exe.py --zip         # Create ZIP archive
python build_exe.py --clean --zip # Both
```

### Output

- **Executable**: `dist/XMLToExcelConverter/XMLToExcelConverter.exe`
- **Portable folder**: `dist/XMLToExcelConverter/`
- **ZIP archive**: `windows_release/XMLToExcelConverter.zip`

---

## Technical Details

### Application Architecture

```
XMLToExcelConverter.exe
  ├─ Python 3.10 (embedded)
  ├─ Flask (web framework)
  ├─ Pandas (data processing)
  ├─ openpyxl (Excel export)
  └─ xmltodict (XML parsing)
```

### How It Works

1. **EXE Launch**
   - PyInstaller extracts bundle to `%TEMP%\xml_excel_*`
   - Python runtime initializes
   - Application code executes

2. **Server Start**
   - Flask finds available port
   - Binds localhost only
   - Opens default browser

3. **User Interaction**
   - Browser shows UI
   - Files uploaded to temp folder
   - XML parsed and processed
   - Excel generated
   - File downloaded

4. **Shutdown**
   - Close browser or console
   - Flask server stops
   - Temporary files cleaned (eventually)

### File Locations

| Item | Location |
|------|----------|
| Executable | `XMLToExcelConverter/XMLToExcelConverter.exe` |
| Python | `XMLToExcelConverter/_internal/python.exe` |
| Libraries | `XMLToExcelConverter/_internal/` |
| Temp files | `%LOCALAPPDATA%/.xml_excel_temp/` |
| Downloads | `%USERPROFILE%/Downloads/` |
| Dynamic temp | `%TEMP%/xml_excel_*/` |

---

## Security & Privacy

### What This Application Does

✅ Processes XML files locally
✅ Generates Excel output locally
✅ Stores files temporarily during processing
✅ Opens browser to localhost

### What This Application Does NOT Do

❌ Connect to internet (except to check if port works)
❌ Send data to external servers
❌ Track user activities
❌ Modify system settings
❌ Require internet access
❌ Collect personal information
❌ Install files outside its folder
❌ Modify Windows registry

---

## Uninstallation

### To Remove

1. Delete the `XMLToExcelConverter` folder
2. Delete temp files: `C:\Users\YourName\.xml_excel_temp\`

That's it! No system changes to revert.

---

## Support & Resources

### Getting Help

1. **Check README files**
   - Main project: `README.md`
   - Technical: `IMPLEMENTATION.md`
   - Testing: `TESTING.md`

2. **Test the installation**
   - Use sample XML files from `test_files/`
   - Check console output for errors

3. **Report Issues**
   - Check system requirements
   - Verify antivirus isn't blocking
   - Try from different location

---

## Version Information

- **Application**: XML to Excel Converter v1.0.0
- **Engine**: Flask web application
- **Python**: 3.10 (embedded)
- **Dependencies**: Flask, Pandas, openpyxl, xmltodict

---

## License

MIT License - Free to use and distribute

---

**Last Updated**: February 9, 2026

For technical documentation and development information, see `IMPLEMENTATION.md` and `README.md`.
