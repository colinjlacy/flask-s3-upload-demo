import logging
import traceback
from flask import Flask, request, jsonify
from functools import wraps
from config import MAX_FILE_SIZE_BYTES, FILE_TYPES
from validators import validate_csv
from services.s3_service import upload_to_s3

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = MAX_FILE_SIZE_BYTES


def require_bearer_token(f):
    """Decorator to require bearer token authentication."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        auth_header = request.headers.get("Authorization")
        if not auth_header:
            return jsonify({"error": "Missing Authorization header"}), 401
        
        if not auth_header.startswith("Bearer "):
            return jsonify({"error": "Invalid Authorization header format"}), 401
        
        # Token validation is handled externally
        # This decorator only checks for presence and format
        return f(*args, **kwargs)
    return decorated_function


@app.route("/health", methods=["GET"])
def health_check():
    """Health check endpoint."""
    return jsonify({"status": "healthy"}), 200


@app.route("/upload", methods=["POST"])
# @require_bearer_token
def upload_csv():
    """
    Upload and validate a CSV file.
    
    Query Parameters:
        file_type: The type of CSV file being uploaded
        
    Request Body:
        multipart/form-data with 'file' field containing the CSV
        
    Returns:
        JSON response with upload confirmation, bytes processed, and S3 URL
    """
    # Validate file_type parameter
    file_type = request.args.get("file_type")
    logger.debug(f"Received upload request with file_type: {file_type}")
    
    if not file_type:
        return jsonify({"error": "Missing required query parameter: file_type"}), 400
    
    if file_type not in FILE_TYPES:
        return jsonify({
            "error": f"Invalid file_type: {file_type}",
            "valid_types": list(FILE_TYPES.keys())
        }), 400
    
    # Validate file presence
    if "file" not in request.files:
        logger.debug("No file in request.files")
        return jsonify({"error": "No file provided"}), 400
    
    file = request.files["file"]
    logger.debug(f"Received file: {file.filename}")
    
    if file.filename == "":
        return jsonify({"error": "No file selected"}), 400
    
    if not file.filename.endswith(".csv"):
        return jsonify({"error": "File must be a CSV"}), 400
    
    # Read file content
    file_content = file.read()
    bytes_processed = len(file_content)
    logger.debug(f"Read {bytes_processed} bytes from file")
    
    # Validate CSV content
    try:
        csv_content = file_content.decode("utf-8")
    except UnicodeDecodeError:
        return jsonify({"error": "File must be UTF-8 encoded"}), 400
    
    logger.debug("Validating CSV content")
    validation_errors = validate_csv(file_type, csv_content)
    if validation_errors:
        logger.debug(f"Validation errors: {validation_errors}")
        return jsonify({
            "error": "Validation failed",
            "validation_errors": validation_errors
        }), 422
    
    logger.debug("Validation passed, uploading to S3")
    
    # Upload to S3
    try:
        upload_result = upload_to_s3(file_content, file_type, file.filename)
    except Exception as e:
        logger.error(f"S3 upload failed: {str(e)}")
        logger.error(traceback.format_exc())
        return jsonify({"error": f"S3 upload failed: {str(e)}"}), 500
    
    return jsonify({
        "message": "File uploaded successfully",
        "bytes_processed": bytes_processed,
        "s3_url": upload_result["s3_url"]
    }), 201


@app.errorhandler(413)
def request_entity_too_large(error):
    """Handle file size limit exceeded."""
    max_mb = MAX_FILE_SIZE_BYTES / (1024 * 1024)
    return jsonify({"error": f"File size exceeds maximum allowed ({max_mb:.0f}MB)"}), 413


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)

