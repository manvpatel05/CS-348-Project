import os
import uuid
from werkzeug.utils import secure_filename

# Configuration
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
MAX_FILE_SIZE = 5 * 1024 * 1024  # 5MB in bytes


def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def get_file_extension(filename):
    """Get file extension from filename"""
    return filename.rsplit('.', 1)[1].lower() if '.' in filename else ''


def generate_unique_filename(original_filename):
    """Generate a unique filename using UUID"""
    extension = get_file_extension(original_filename)
    unique_name = f"{uuid.uuid4().hex}.{extension}"
    return unique_name


def save_upload_file(file, upload_folder):
    """
    Save uploaded file with validation
    Returns: (success: bool, message: str, filename: str or None)
    """
    if not file:
        return False, 'No file provided', None

    if file.filename == '':
        return False, 'No file selected', None

    if not allowed_file(file.filename):
        return False, f'Invalid file type. Allowed types: {", ".join(ALLOWED_EXTENSIONS)}', None

    # Generate unique filename
    filename = generate_unique_filename(file.filename)

    # Ensure upload directory exists
    os.makedirs(upload_folder, exist_ok=True)

    # Save file
    filepath = os.path.join(upload_folder, filename)
    file.save(filepath)

    return True, 'File uploaded successfully', filename


def delete_file(filename, upload_folder):
    """Delete a file from the upload folder"""
    if not filename:
        return False, 'No filename provided'

    filepath = os.path.join(upload_folder, filename)

    if os.path.exists(filepath):
        try:
            os.remove(filepath)
            return True, 'File deleted successfully'
        except Exception as e:
            return False, f'Error deleting file: {str(e)}'

    return False, 'File not found'
