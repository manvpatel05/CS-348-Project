from flask import Blueprint, request, jsonify
from datetime import datetime
from models import db, Report

report_bp = Blueprint('report', __name__, url_prefix='/api')

@report_bp.route('/reports', methods=['GET'])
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

@report_bp.route('/reports/<int:report_id>', methods=['GET'])
def get_report(report_id):
    """Get a specific report by ID"""
    try:
        report = Report.query.get(report_id)
        if not report:
            return jsonify({'error': 'Report not found'}), 404
        return jsonify(report.to_dict()), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@report_bp.route('/reports', methods=['POST'])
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

@report_bp.route('/reports/<int:report_id>', methods=['PUT'])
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
            try:
                report.date_reported = datetime.strptime(data['date_reported'], '%Y-%m-%d').date()
            except ValueError:
                return jsonify({'error': 'date_reported must be in YYYY-MM-DD format'}), 400

        db.session.commit()
        return jsonify(report.to_dict()), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@report_bp.route('/reports/<int:report_id>', methods=['DELETE'])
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
