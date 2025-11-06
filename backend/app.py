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

# Initialize database and import models
from models import db, User, Item, Report, Match
db.init_app(app)

# Routes
@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'healthy'}), 200

@app.route('/api/auth/login', methods=['POST'])
def login():
    try:
        data = request.get_json()

        if not data or not data.get('username') or not data.get('password'):
            return jsonify({'error': 'Username and password are required'}), 400

        user = User.query.filter_by(username=data['username']).first()

        if not user or not user.check_password(data['password']):
            return jsonify({'error': 'Invalid username or password'}), 401

        return jsonify(user.to_dict()), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/users', methods=['GET'])
def get_users():
    try:
        users = User.query.all()
        return jsonify([user.to_dict() for user in users]), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/users', methods=['POST'])
def create_user():
    try:
        data = request.get_json()

        if not data or not data.get('first_name') or not data.get('last_name') or not data.get('username') or not data.get('email') or not data.get('password'):
            return jsonify({'error': 'First name, last name, username, email, and password are required'}), 400

        # Check if user already exists
        existing_user = User.query.filter(
            (User.username == data['username']) | (User.email == data['email'])
        ).first()

        if existing_user:
            return jsonify({'error': 'User with this username or email already exists'}), 409

        new_user = User(
            first_name=data['first_name'],
            last_name=data['last_name'],
            username=data['username'],
            email=data['email']
        )
        new_user.set_password(data['password'])

        db.session.add(new_user)
        db.session.commit()

        return jsonify(new_user.to_dict()), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@app.route('/api/users/<int:user_id>', methods=['GET'])
def get_user(user_id):
    try:
        user = User.query.get(user_id)
        if not user:
            return jsonify({'error': 'User not found'}), 404
        return jsonify(user.to_dict()), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/users/<int:user_id>', methods=['PUT'])
def update_user(user_id):
    try:
        user = User.query.get(user_id)
        if not user:
            return jsonify({'error': 'User not found'}), 404

        data = request.get_json()

        if data.get('first_name'):
            user.first_name = data['first_name']
        if data.get('last_name'):
            user.last_name = data['last_name']
        if data.get('username'):
            user.username = data['username']
        if data.get('email'):
            user.email = data['email']

        db.session.commit()
        return jsonify(user.to_dict()), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@app.route('/api/users/<int:user_id>', methods=['DELETE'])
def delete_user(user_id):
    try:
        user = User.query.get(user_id)
        if not user:
            return jsonify({'error': 'User not found'}), 404

        db.session.delete(user)
        db.session.commit()
        return jsonify({'message': 'User deleted successfully'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

# Item Routes
@app.route('/api/items', methods=['GET'])
def get_items():
    """Get all items"""
    try:
        items = Item.query.all()
        return jsonify([item.to_dict() for item in items]), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/items/<int:item_id>', methods=['GET'])
def get_item(item_id):
    """Get a specific item by ID"""
    try:
        item = Item.query.get(item_id)
        if not item:
            return jsonify({'error': 'Item not found'}), 404
        return jsonify(item.to_dict()), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/items', methods=['POST'])
def create_item():
    """Create a new item"""
    try:
        data = request.get_json()

        if not data or not data.get('name'):
            return jsonify({'error': 'Item name is required'}), 400

        new_item = Item(
            name=data['name'],
            type=data.get('type'),
            color=data.get('color'),
            description=data.get('description'),
            image_url=data.get('image_url')
        )

        db.session.add(new_item)
        db.session.commit()

        return jsonify(new_item.to_dict()), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@app.route('/api/items/<int:item_id>', methods=['PUT'])
def update_item(item_id):
    """Update an existing item"""
    try:
        item = Item.query.get(item_id)
        if not item:
            return jsonify({'error': 'Item not found'}), 404

        data = request.get_json()

        if data.get('name'):
            item.name = data['name']
        if data.get('type') is not None:
            item.type = data['type']
        if data.get('color') is not None:
            item.color = data['color']
        if data.get('description') is not None:
            item.description = data['description']
        if data.get('image_url') is not None:
            item.image_url = data['image_url']

        db.session.commit()
        return jsonify(item.to_dict()), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@app.route('/api/items/<int:item_id>', methods=['DELETE'])
def delete_item(item_id):
    """Delete an item"""
    try:
        item = Item.query.get(item_id)
        if not item:
            return jsonify({'error': 'Item not found'}), 404

        db.session.delete(item)
        db.session.commit()
        return jsonify({'message': 'Item deleted successfully'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

# Report Routes
@app.route('/api/reports', methods=['GET'])
def get_reports():
    """Get all reports with optional filtering"""
    try:
        # Optional query parameters for filtering
        report_type = request.args.get('type')  # 'lost' or 'found'
        status = request.args.get('status')  # 'open', 'matched', 'closed'
        user_id = request.args.get('user_id')

        query = Report.query

        if report_type:
            query = query.filter_by(report_type=report_type)
        if status:
            query = query.filter_by(status=status)
        if user_id:
            query = query.filter_by(user_id=user_id)

        reports = query.all()
        return jsonify([report.to_dict() for report in reports]), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/reports/<int:report_id>', methods=['GET'])
def get_report(report_id):
    """Get a specific report by ID"""
    try:
        report = Report.query.get(report_id)
        if not report:
            return jsonify({'error': 'Report not found'}), 404
        return jsonify(report.to_dict()), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/reports', methods=['POST'])
def create_report():
    """Create a new report"""
    try:
        data = request.get_json()

        # Validate required fields
        required_fields = ['user_id', 'item_id', 'report_type', 'location', 'date_reported']
        for field in required_fields:
            if not data or not data.get(field):
                return jsonify({'error': f'{field} is required'}), 400

        # Validate report_type
        if data['report_type'] not in ['lost', 'found']:
            return jsonify({'error': 'report_type must be either "lost" or "found"'}), 400

        # Parse date_reported (expecting ISO format: YYYY-MM-DD)
        from datetime import datetime
        try:
            date_reported = datetime.strptime(data['date_reported'], '%Y-%m-%d').date()
        except ValueError:
            return jsonify({'error': 'date_reported must be in YYYY-MM-DD format'}), 400

        new_report = Report(
            user_id=data['user_id'],
            item_id=data['item_id'],
            report_type=data['report_type'],
            location=data['location'],
            date_reported=date_reported,
            status=data.get('status', 'open'),
            image_url=data.get('image_url')
        )

        db.session.add(new_report)
        db.session.commit()

        return jsonify(new_report.to_dict()), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@app.route('/api/reports/<int:report_id>', methods=['PUT'])
def update_report(report_id):
    """Update an existing report"""
    try:
        report = Report.query.get(report_id)
        if not report:
            return jsonify({'error': 'Report not found'}), 404

        data = request.get_json()

        if data.get('location'):
            report.location = data['location']
        if data.get('status'):
            report.status = data['status']
        if data.get('image_url') is not None:
            report.image_url = data['image_url']
        if data.get('date_reported'):
            from datetime import datetime
            try:
                report.date_reported = datetime.strptime(data['date_reported'], '%Y-%m-%d').date()
            except ValueError:
                return jsonify({'error': 'date_reported must be in YYYY-MM-DD format'}), 400

        db.session.commit()
        return jsonify(report.to_dict()), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@app.route('/api/reports/<int:report_id>', methods=['DELETE'])
def delete_report(report_id):
    """Delete a report"""
    try:
        report = Report.query.get(report_id)
        if not report:
            return jsonify({'error': 'Report not found'}), 404

        db.session.delete(report)
        db.session.commit()
        return jsonify({'message': 'Report deleted successfully'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

# Match Routes
@app.route('/api/matches', methods=['GET'])
def get_matches():
    """Get all matches with optional filtering"""
    try:
        # Optional query parameters for filtering
        report_id = request.args.get('report_id')
        reporter_id = request.args.get('reporter_id')
        claimer_id = request.args.get('claimer_id')
        status = request.args.get('status')  # 'pending', 'confirmed', 'rejected'

        query = Match.query

        if report_id:
            query = query.filter_by(report_id=report_id)
        if reporter_id:
            query = query.filter_by(reporter_id=reporter_id)
        if claimer_id:
            query = query.filter_by(claimer_id=claimer_id)
        if status:
            query = query.filter_by(status=status)

        matches = query.all()
        return jsonify([match.to_dict() for match in matches]), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/matches/<int:match_id>', methods=['GET'])
def get_match(match_id):
    """Get a specific match by ID"""
    try:
        match = Match.query.get(match_id)
        if not match:
            return jsonify({'error': 'Match not found'}), 404
        return jsonify(match.to_dict()), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/matches', methods=['POST'])
def create_match():
    """Create a new match"""
    try:
        data = request.get_json()

        # Validate required fields
        required_fields = ['report_id', 'reporter_id', 'claimer_id']
        for field in required_fields:
            if not data or not data.get(field):
                return jsonify({'error': f'{field} is required'}), 400

        # Validate that reporter and claimer are different users
        if data['reporter_id'] == data['claimer_id']:
            return jsonify({'error': 'Reporter and claimer must be different users'}), 400

        new_match = Match(
            report_id=data['report_id'],
            reporter_id=data['reporter_id'],
            claimer_id=data['claimer_id'],
            status=data.get('status', 'pending'),
            notes=data.get('notes')
        )

        db.session.add(new_match)
        db.session.commit()

        return jsonify(new_match.to_dict()), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@app.route('/api/matches/<int:match_id>', methods=['PUT'])
def update_match(match_id):
    """Update an existing match"""
    try:
        match = Match.query.get(match_id)
        if not match:
            return jsonify({'error': 'Match not found'}), 404

        data = request.get_json()

        if data.get('status'):
            # Validate status
            if data['status'] not in ['pending', 'confirmed', 'rejected']:
                return jsonify({'error': 'status must be "pending", "confirmed", or "rejected"'}), 400
            match.status = data['status']

        if data.get('notes') is not None:
            match.notes = data['notes']

        db.session.commit()
        return jsonify(match.to_dict()), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@app.route('/api/matches/<int:match_id>', methods=['DELETE'])
def delete_match(match_id):
    """Delete a match"""
    try:
        match = Match.query.get(match_id)
        if not match:
            return jsonify({'error': 'Match not found'}), 404

        db.session.delete(match)
        db.session.commit()
        return jsonify({'message': 'Match deleted successfully'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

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
