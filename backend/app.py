from flask import Flask, request, jsonify, make_response, send_from_directory
from flask_cors import CORS
from os import environ, path
from dotenv import load_dotenv
from utils import save_upload_file, delete_file, UPLOAD_FOLDER, MAX_FILE_SIZE

# Load environment variables
load_dotenv()

app = Flask(__name__)
CORS(app)

# Database configuration
app.config['SQLALCHEMY_DATABASE_URI'] = environ.get('DATABASE_URL', 'postgresql://postgres:Frozspher%4025@localhost:5432/CS-348-Project')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# File upload configuration
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = MAX_FILE_SIZE

# Initialize database
from models import db
db.init_app(app)

# Register blueprints
from routes import user_bp, item_bp, report_bp, match_bp, analytics_bp

app.register_blueprint(user_bp)
app.register_blueprint(item_bp)
app.register_blueprint(report_bp)
app.register_blueprint(match_bp)
app.register_blueprint(analytics_bp)

# Health check endpoint
@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'healthy'}), 200

# File Upload Routes
@app.route('/api/upload', methods=['POST'])
def upload_file():
    """Upload an image file and return the URL"""
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file part in request'}), 400

        file = request.files['file']

        success, message, filename = save_upload_file(file, app.config['UPLOAD_FOLDER'])

        if not success:
            return jsonify({'error': message}), 400

        # Generate URL for the uploaded file
        file_url = f'/api/uploads/{filename}'

        return jsonify({
            'message': message,
            'filename': filename,
            'url': file_url
        }), 201

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/uploads/<filename>', methods=['GET'])
def serve_upload(filename):
    """Serve uploaded files"""
    try:
        return send_from_directory(app.config['UPLOAD_FOLDER'], filename)
    except Exception as e:
        return jsonify({'error': 'File not found'}), 404

@app.route('/api/uploads/<filename>', methods=['DELETE'])
def delete_upload(filename):
    """Delete an uploaded file"""
    try:
        success, message = delete_file(filename, app.config['UPLOAD_FOLDER'])

        if not success:
            return jsonify({'error': message}), 404

        return jsonify({'message': message}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Create tables
with app.app_context():
    db.create_all()

if __name__ == '__main__':
    app.run(debug=True, port=5001)
