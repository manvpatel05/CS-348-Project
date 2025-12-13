from flask import Blueprint, request, jsonify
from datetime import datetime
from sqlalchemy import or_
from models import db, Report, Item

report_bp = Blueprint('report', __name__, url_prefix='/api')

@report_bp.route('/reports', methods=['GET'])
def get_reports():
    """Get all reports with optional SQL-based filtering"""
    try:
        # Basic filters
        report_type = request.args.get('type')  # 'lost' or 'found'
        status = request.args.get('status')  # 'open', 'matched', 'closed'
        user_id = request.args.get('user_id')

        # Advanced filters for search and item attributes
        search = request.args.get('search')  # Search in name, description, location
        item_type = request.args.get('item_type')  # Filter by item type
        item_color = request.args.get('item_color')  # Filter by item color

        # Start with base query joining Report and Item tables
        query = db.session.query(Report).join(Item, Report.item_id == Item.item_id)

        # Apply basic filters
        if report_type:
            query = query.filter(Report.report_type == report_type)
        if status:
            query = query.filter(Report.status == status)
        if user_id:
            query = query.filter(Report.user_id == user_id)

        # Apply search filter using SQL LIKE with OR conditions
        if search:
            search_pattern = f'%{search}%'
            query = query.filter(
                or_(
                    Item.name.ilike(search_pattern),
                    Item.description.ilike(search_pattern),
                    Report.location.ilike(search_pattern)
                )
            )

        # Apply item type filter
        if item_type and item_type != 'all':
            query = query.filter(Item.type == item_type)

        # Apply item color filter
        if item_color and item_color != 'all':
            query = query.filter(Item.color == item_color)

        # Execute query and get results
        reports = query.all()
        return jsonify([report.to_dict() for report in reports]), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@report_bp.route('/reports/filter-options', methods=['GET'])
def get_filter_options():
    """Get unique item types and colors for filter dropdowns using SQL"""
    try:
        report_type = request.args.get('type')  # 'lost' or 'found'
        status = request.args.get('status', 'open')

        query = db.session.query(Item).join(Report, Report.item_id == Item.item_id)

        if report_type:
            query = query.filter(Report.report_type == report_type)
        if status:
            query = query.filter(Report.status == status)

        types_query = query.with_entities(Item.type).filter(Item.type.isnot(None)).distinct()
        unique_types = [t[0] for t in types_query.all()]

        colors_query = query.with_entities(Item.color).filter(Item.color.isnot(None)).distinct()
        unique_colors = [c[0] for c in colors_query.all()]

        return jsonify({
            'types': sorted(unique_types),
            'colors': sorted(unique_colors)
        }), 200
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

        required_fields = ['user_id', 'item_id', 'report_type', 'location', 'date_reported']
        for field in required_fields:
            if not data or not data.get(field):
                return jsonify({'error': f'{field} is required'}), 400

        if data['report_type'] not in ['lost', 'found']:
            return jsonify({'error': 'report_type must be either "lost" or "found"'}), 400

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
