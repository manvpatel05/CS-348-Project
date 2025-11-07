from flask import Blueprint

# Import all route blueprints
from .user_routes import user_bp
from .item_routes import item_bp
from .report_routes import report_bp
from .match_routes import match_bp
from .analytics_routes import analytics_bp

__all__ = ['user_bp', 'item_bp', 'report_bp', 'match_bp', 'analytics_bp']
