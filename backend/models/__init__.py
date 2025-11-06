from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

# Import all models
from .user import User
from .item import Item
from .report import Report
from .match import Match

__all__ = ['db', 'User', 'Item', 'Report', 'Match']
