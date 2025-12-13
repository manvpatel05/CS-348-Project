from . import db
from datetime import datetime, timezone


class Item(db.Model):
    __tablename__ = 'items'

    item_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    # Index: Speeds up filtering by item category (Wallet, Phone, Keys, etc.)
    type = db.Column(db.String(100), nullable=True, index=True)
    # Index: Speeds up filtering by item color (Black, Blue, Red, etc.)
    color = db.Column(db.String(50), nullable=True, index=True)
    description = db.Column(db.Text, nullable=True)
    image_url = db.Column(db.String(500), nullable=True)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    # Relationships
    reports = db.relationship('Report', backref='item', lazy=True, cascade='all, delete-orphan')

    def to_dict(self):
        return {
            'item_id': self.item_id,
            'name': self.name,
            'type': self.type,
            'color': self.color,
            'description': self.description,
            'image_url': self.image_url,
            'created_at': self.created_at.isoformat()
        }
