"""
XML to Excel Converter - Main Entry Point

This is the entry point for the application when run directly or via PyInstaller.
It handles starting the Flask server and opening the default browser.
"""

import sys
import os
import webbrowser
import threading
import time
from pathlib import Path
import socket
from contextlib import closing

# Ensure package imports work
sys.path.insert(0, str(Path(__file__).parent))

from web.app import create_app


def find_free_port(host: str = '127.0.0.1', start_port: int = 5000, max_attempts: int = 10) -> int:
    """
    Find a free port to bind the Flask server.
    
    Args:
        host: The host to check (default: 127.0.0.1)
        start_port: The port to start checking from (default: 5000)
        max_attempts: Maximum number of ports to try
        
    Returns:
        An available port number
    """
    for port_offset in range(max_attempts):
        port = start_port + port_offset
        try:
            with closing(socket.socket(socket.AF_INET, socket.SOCK_STREAM)) as sock:
                sock.bind((host, port))
                return port
        except OSError:
            continue
    
    raise RuntimeError(f"Could not find free port between {start_port} and {start_port + max_attempts}")


def open_browser_later(url: str, delay: float = 1.5) -> None:
    """
    Open browser after a delay to ensure server is ready.
    
    Args:
        url: The URL to open
        delay: Delay in seconds before opening browser
    """
    def _open():
        time.sleep(delay)
        try:
            webbrowser.open(url)
        except Exception as e:
            print(f"Warning: Could not automatically open browser. Visit {url} manually.", file=sys.stderr)
    
    thread = threading.Thread(target=_open, daemon=True)
    thread.start()


def main():
    """
    Main entry point for the application.
    
    Starts Flask server on an available port and opens the default browser.
    """
    try:
        # Find available port
        host = '127.0.0.1'
        port = find_free_port(host)
        
        # Create Flask app
        app = create_app(debug=False)
        
        # Prepare URLs
        server_url = f'http://{host}:{port}'
        
        print("\n" + "=" * 70)
        print("🚀 XML to Excel Converter")
        print("=" * 70)
        print(f"\n📍 Starting server on: {server_url}")
        print(f"🌐 Opening browser...\n")
        
        # Open browser asynchronously
        open_browser_later(server_url, delay=1.5)
        
        # Start Flask server
        # Using development server for local use - single-threaded, not exposed to network
        app.run(
            host=host,
            port=port,
            debug=False,
            use_reloader=False,  # Disable reloader for PyInstaller
            use_debugger=False,   # Disable debugger for better UX
            threaded=True,         # Handle multiple requests
        )
        
    except KeyboardInterrupt:
        print("\n\n👋 Shutting down...")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
