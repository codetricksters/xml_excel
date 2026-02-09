#!/usr/bin/env python3
"""
XML to Excel Converter - Main Entry Point

This script starts the Flask web application.
Access the application at http://localhost:5000

Usage:
    python main.py

Environment:
    - Python 3.9+
    - Dependencies: flask, pandas, openpyxl, xmltodict

For programmatic usage examples, see:
    python example_usage.py
"""

import sys
from pathlib import Path

# Ensure we can import modules from this directory
sys.path.insert(0, str(Path(__file__).parent))

try:
    from app import app

    print("\n" + "=" * 60)
    print("🚀 XML to Excel Web Application")
    print("=" * 60)
    print("\n📍 Starting application...")
    print("   🌐 Web Interface: http://localhost:5000")
    print("   🔄 API Endpoint: http://localhost:5000/api/upload")
    print("   💚 Health Check: http://localhost:5000/api/health")
    print("\n⌨️  Press Ctrl+C to stop the server\n")

    app.run(debug=True, host="0.0.0.0", port=5000)

except ImportError as e:
    print("\n" + "=" * 60)
    print("❌ Dependency Error")
    print("=" * 60)
    print(f"\nMissing dependency: {e}")
    print("\nPlease install required packages:")
    print("  pip install -r requirements.txt")
    print("\nOr install individually:")
    print("  pip install flask pandas openpyxl xmltodict werkzeug")
    sys.exit(1)

except Exception as e:
    print("\n" + "=" * 60)
    print("❌ Application Error")
    print("=" * 60)
    print(f"\nError: {e}")
    print("\nFor debugging, run:")
    print("  python -m flask --app app run --debug")
    sys.exit(1)
