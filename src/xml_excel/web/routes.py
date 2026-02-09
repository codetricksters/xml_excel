"""
Flask Routes

Define all web application endpoints.
"""

from flask import Blueprint, render_template, request, send_file, jsonify, current_app
from werkzeug.utils import secure_filename
from werkzeug.exceptions import RequestEntityTooLarge
from datetime import datetime
from typing import Dict, Tuple

from ..services.parser import parse_and_flatten_xml
from ..export import export_to_excel_bytes


def create_routes_blueprint() -> Blueprint:
    """
    Create and configure the routes blueprint.
    
    Returns:
        Configured Blueprint with all routes
    """
    bp = Blueprint('main', __name__)
    
    ALLOWED_EXTENSIONS = {'xml'}
    MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB per file
    MAX_FILES = 5000  # Maximum files per upload
    
    def allowed_file(filename: str) -> bool:
        """Check if file extension is allowed."""
        return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS
    
    @bp.route('/')
    def index():
        """Render the main upload page."""
        return render_template('index.html')
    
    @bp.route('/api/upload', methods=['POST'])
    def upload_files():
        """
        Handle XML file uploads and processing.
        
        Expected: Form data with 'files' field containing XML files
        Returns: Excel file download or error message
        """
        try:
            # Check if files were provided
            if 'files' not in request.files or len(request.files.getlist('files')) == 0:
                return jsonify({'error': 'No files provided'}), 400
            
            files = request.files.getlist('files')
            
            # Validate number of files
            if len(files) > MAX_FILES:
                return jsonify({
                    'error': f'Too many files. Maximum {MAX_FILES} files allowed.'
                }), 400
            
            # Parse and flatten each XML file
            file_data: Dict[str, list] = {}
            errors = {}
            
            for file in files:
                if file.filename == '':
                    continue
                
                if not allowed_file(file.filename):
                    errors[file.filename] = 'Invalid file type. Only .xml files allowed.'
                    continue
                
                try:
                    # Read file content
                    content = file.read()
                    
                    # Validate file size
                    if len(content) > MAX_FILE_SIZE:
                        errors[file.filename] = f'File too large. Max size: {MAX_FILE_SIZE / 1024 / 1024:.1f}MB'
                        continue
                    
                    # Parse and flatten XML
                    rows = parse_and_flatten_xml(content)
                    
                    if not rows:
                        errors[file.filename] = 'XML file produced no data rows'
                        continue
                    
                    # Store processed data
                    file_data[secure_filename(file.filename)] = rows
                    
                except ValueError as e:
                    errors[file.filename] = f'XML Error: {str(e)}'
                except Exception as e:
                    errors[file.filename] = f'Processing Error: {str(e)}'
            
            # Check if we have any valid files
            if not file_data:
                error_message = 'No valid files could be processed. Errors: ' + '; '.join(
                    f"{k}: {v}" for k, v in errors.items()
                )
                return jsonify({'error': error_message}), 400
            
            # Generate Excel file
            excel_bytes, metadata = export_to_excel_bytes(file_data)
            
            # Send Excel file
            return send_file(
                excel_bytes,
                mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
                as_attachment=True,
                download_name=f'output_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx'
            )
            
        except RequestEntityTooLarge:
            return jsonify({
                'error': 'Total file size too large. Maximum 200MB total allowed.'
            }), 413
        except Exception as e:
            return jsonify({
                'error': f'Unexpected error: {str(e)}'
            }), 500
    
    @bp.route('/api/health', methods=['GET'])
    def health_check():
        """Health check endpoint."""
        return jsonify({'status': 'ok', 'timestamp': datetime.now().isoformat()})
    
    @bp.errorhandler(400)
    def bad_request(e):
        """Handle bad request errors."""
        return jsonify({'error': 'Bad request'}), 400
    
    @bp.errorhandler(413)
    def request_entity_too_large(e):
        """Handle file too large errors."""
        return jsonify({'error': 'File or total upload size too large'}), 413
    
    @bp.errorhandler(500)
    def internal_error(e):
        """Handle internal server errors."""
        return jsonify({'error': 'Internal server error'}), 500
    
    return bp
