from flask import Blueprint, request, jsonify
from sqlalchemy import func
from models import db, Report, Item, Match

analytics_bp = Blueprint('analytics', __name__, url_prefix='/api')

@analytics_bp.route('/analytics/user/<int:user_id>', methods=['GET'])
def get_user_analytics(user_id):
    """Get analytics for a specific user's reports using SQL aggregations"""
    try:
        # Total reports by type
        reports_by_type = db.session.query(
            Report.report_type,
            func.count(Report.report_id).label('count')
        ).filter(
            Report.user_id == user_id
        ).group_by(Report.report_type).all()

        # Reports by status
        reports_by_status = db.session.query(
            Report.status,
            func.count(Report.report_id).label('count')
        ).filter(
            Report.user_id == user_id
        ).group_by(Report.status).all()

        # Reports by item category
        reports_by_category = db.session.query(
            Item.type,
            func.count(Report.report_id).label('count')
        ).join(
            Report, Report.item_id == Item.item_id
        ).filter(
            Report.user_id == user_id,
            Item.type.isnot(None)
        ).group_by(Item.type).order_by(func.count(Report.report_id).desc()).all()

        # Most common locations
        reports_by_location = db.session.query(
            Report.location,
            func.count(Report.report_id).label('count')
        ).filter(
            Report.user_id == user_id
        ).group_by(Report.location).order_by(func.count(Report.report_id).desc()).limit(5).all()

        # Total matches
        total_matches = db.session.query(
            func.count(Match.match_id)
        ).filter(
            (Match.reporter_id == user_id) | (Match.claimer_id == user_id)
        ).scalar()

        # Confirmed matches
        confirmed_matches = db.session.query(
            func.count(Match.match_id)
        ).filter(
            ((Match.reporter_id == user_id) | (Match.claimer_id == user_id)),
            Match.status == 'confirmed'
        ).scalar()

        # Most common colors
        reports_by_color = db.session.query(
            Item.color,
            func.count(Report.report_id).label('count')
        ).join(
            Report, Report.item_id == Item.item_id
        ).filter(
            Report.user_id == user_id,
            Item.color.isnot(None)
        ).group_by(Item.color).order_by(func.count(Report.report_id).desc()).limit(5).all()

        return jsonify({
            'by_type': [{'type': r[0], 'count': r[1]} for r in reports_by_type],
            'by_status': [{'status': r[0], 'count': r[1]} for r in reports_by_status],
            'by_category': [{'category': r[0], 'count': r[1]} for r in reports_by_category],
            'by_location': [{'location': r[0], 'count': r[1]} for r in reports_by_location],
            'by_color': [{'color': r[0], 'count': r[1]} for r in reports_by_color],
            'total_matches': total_matches or 0,
            'confirmed_matches': confirmed_matches or 0
        }), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500
