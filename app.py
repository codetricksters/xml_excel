"""
XML to Excel Web Application

A Flask-based web application that allows users to upload multiple XML files,
parse them, group by schema similarity, and export to Excel.

Features:
- Multiple file upload
- Automatic schema detection and grouping
- Prevents combining unrelated schemas
- Single Excel output with multiple worksheets
- Comprehensive error handling
"""

from flask import Flask, render_template, request, send_file, jsonify
from werkzeug.utils import secure_filename
from werkzeug.exceptions import RequestEntityTooLarge
import os
import sys
from pathlib import Path
from datetime import datetime
from typing import Dict, Tuple

# Add project root to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from parsers.xml_parser import parse_and_flatten_xml
from exporters.excel_exporter import export_to_excel_bytes

# Configuration
UPLOAD_FOLDER = "/tmp/xml_uploads"
ALLOWED_EXTENSIONS = {"xml"}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB per file
MAX_FILES = 500

# Create upload folder if it doesn't exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app = Flask(__name__)
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = MAX_FILE_SIZE * MAX_FILES


def allowed_file(filename: str) -> bool:
    """Check if file extension is allowed."""
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route("/")
def index():
    """Render the main upload page."""
    return render_template("index.html")


@app.route("/api/upload", methods=["POST"])
def upload_files():
    """
    Handle XML file uploads and processing.

    Expected: Form data with 'files' field containing XML files
    Returns: JSON with Excel file download link or error message
    """
    try:
        # Check if files were provided
        if "files" not in request.files or len(request.files.getlist("files")) == 0:
            return jsonify({"error": "No files provided"}), 400

        files = request.files.getlist("files")

        # Validate number of files
        if len(files) > MAX_FILES:
            return jsonify(
                {"error": f"Too many files. Maximum {MAX_FILES} files allowed."}
            ), 400

        # Parse and flatten each XML file
        file_data: Dict[str, list] = {}
        errors = {}

        for file in files:
            if file.filename == "":
                continue

            if not allowed_file(file.filename):
                errors[file.filename] = "Invalid file type. Only .xml files allowed."
                continue

            try:
                # Read file content
                content = file.read()
                # Validate file size
                if len(content) > MAX_FILE_SIZE:
                    errors[file.filename] = (
                        f"File too large. Max size: {MAX_FILE_SIZE / 1024 / 1024:.1f}MB"
                    )
                    continue

                # Parse and flatten XML
                rows = parse_and_flatten_xml(content)

                if not rows:
                    errors[file.filename] = "XML file produced no data rows"
                    continue

                # Store processed data
                file_data[secure_filename(file.filename)] = rows

            except ValueError as e:
                errors[file.filename] = f"XML Error: {str(e)}"
            except Exception as e:
                errors[file.filename] = f"Processing Error: {str(e)}"

        # Check if we have any valid files
        if not file_data:
            error_message = "No valid files could be processed. Errors: " + "; ".join(
                f"{k}: {v}" for k, v in errors.items()
            )
            return jsonify({"error": error_message}), 400

        # Generate Excel file
        excel_bytes, metadata = export_to_excel_bytes(file_data)

        # Prepare success response
        response_data = {
            "success": True,
            "message": f"Processed {len(file_data)} file(s) successfully",
            "metadata": metadata,
            "file_download": "success",  # Indicates client should download
        }

        # Add warnings if some files had errors
        if errors:
            response_data["warnings"] = errors

        # Send Excel file
        return send_file(
            excel_bytes,
            mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            as_attachment=True,
            download_name=f"output_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
        )

    except RequestEntityTooLarge:
        return jsonify(
            {"error": "Total file size too large. Maximum 200MB total allowed."}
        ), 413
    except Exception as e:
        return jsonify({"error": f"Unexpected error: {str(e)}"}), 500


@app.route("/api/health", methods=["GET"])
def health_check():
    """Health check endpoint."""
    return jsonify({"status": "ok", "timestamp": datetime.now().isoformat()})


@app.errorhandler(400)
def bad_request(e):
    """Handle bad request errors."""
    return jsonify({"error": "Bad request"}), 400


@app.errorhandler(413)
def request_entity_too_large(e):
    """Handle file too large errors."""
    return jsonify({"error": "File or total upload size too large"}), 413


@app.errorhandler(500)
def internal_error(e):
    """Handle internal server errors."""
    return jsonify({"error": "Internal server error"}), 500


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
