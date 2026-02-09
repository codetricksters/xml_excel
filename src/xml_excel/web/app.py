"""
Flask Web Application Factory

Creates and configures the Flask application with production-safe settings.
"""

from flask import Flask
import os
import sys
from pathlib import Path


def create_app(debug: bool = False) -> Flask:
    """
    Create and configure the Flask application.
    
    Args:
        debug: Whether to enable debug mode (False for production)
        
    Returns:
        Configured Flask application instance
    """
    # Determine template and static folder paths
    # This works whether running from source or PyInstaller bundle
    if getattr(sys, 'frozen', False) and hasattr(sys, '_MEIPASS'):
        # PyInstaller bundled executable
        base_dir = Path(sys._MEIPASS) / 'xml_excel'
    else:
        # Development/source mode
        base_dir = Path(__file__).parent
    
    template_dir = str(base_dir / 'templates')
    static_dir = str(base_dir / 'static')
    
    # Create Flask app
    app = Flask(
        __name__,
        template_folder=template_dir,
        static_folder=static_dir
    )
    
    # Configuration
    app.config.update(
        DEBUG=debug,
        ENV='production' if not debug else 'development',
        # Security settings
        SECRET_KEY=os.urandom(32).hex(),  # Auto-generated secret key
        SESSION_COOKIE_SECURE=True,
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE='Strict',
        # Upload settings
        MAX_CONTENT_LENGTH=200 * 1024 * 1024,  # 200MB max total
        UPLOAD_FOLDER=str(Path.home() / '.xml_excel_temp'),  # User temp directory
    )
    
    # Ensure upload folder exists
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    
    # Register blueprints/routes
    from .routes import create_routes_blueprint
    routes_bp = create_routes_blueprint()
    app.register_blueprint(routes_bp)
    
    return app
