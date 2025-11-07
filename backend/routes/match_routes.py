from flask import Blueprint, request, jsonify
from models import db, Match

match_bp = Blueprint('match', __name__, url_prefix='/api')

@match_bp.route('/matches', methods=['GET'])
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
        return jsonify([match.to_dict(include_details=True) for match in matches]), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@match_bp.route('/matches/<int:match_id>', methods=['GET'])
def get_match(match_id):
    """Get a specific match by ID"""
    try:
        match = Match.query.get(match_id)
        if not match:
            return jsonify({'error': 'Match not found'}), 404
        return jsonify(match.to_dict(include_details=True)), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@match_bp.route('/matches', methods=['POST'])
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

@match_bp.route('/matches/<int:match_id>', methods=['PUT'])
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

@match_bp.route('/matches/<int:match_id>', methods=['DELETE'])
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
