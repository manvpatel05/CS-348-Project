from . import db
from datetime import datetime, timezone


class Report(db.Model):
    __tablename__ = 'reports'

    report_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    item_id = db.Column(db.Integer, db.ForeignKey('items.item_id'), nullable=False)
    report_type = db.Column(db.Enum('lost', 'found', name='report_type_enum'), nullable=False)
    location = db.Column(db.String(255), nullable=False)
    date_reported = db.Column(db.Date, nullable=False)
    status = db.Column(db.String(20), default='open')
    image_url = db.Column(db.String(500), nullable=True)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    # Relationships
    matches = db.relationship('Match', backref='report', lazy=True, cascade='all, delete-orphan')

    def to_dict(self, include_item=True, include_user=False):
        result = {
            'report_id': self.report_id,
            'user_id': self.user_id,
            'item_id': self.item_id,
            'report_type': self.report_type,
            'location': self.location,
            'date_reported': self.date_reported.isoformat() if self.date_reported else None,
            'status': self.status,
            'image_url': self.image_url,
            'created_at': self.created_at.isoformat()
        }

        # Include item details
        if include_item and self.item:
            result['item'] = self.item.to_dict()

        # Include user details (for contact info when needed)
        if include_user and self.user:
            result['user'] = {
                'id': self.user.id,
                'first_name': self.user.first_name,
                'last_name': self.user.last_name,
                'username': self.user.username,
                'email': self.user.email
            }

        return result
