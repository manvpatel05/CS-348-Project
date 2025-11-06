from . import db
from datetime import datetime, timezone


class Match(db.Model):
    __tablename__ = 'matches'

    match_id = db.Column(db.Integer, primary_key=True)
    report_id = db.Column(db.Integer, db.ForeignKey('reports.report_id'), nullable=False)
    reporter_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    claimer_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    status = db.Column(db.String(20), default='pending')
    date_matched = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    notes = db.Column(db.Text, nullable=True)

    def to_dict(self):
        return {
            'match_id': self.match_id,
            'report_id': self.report_id,
            'reporter_id': self.reporter_id,
            'claimer_id': self.claimer_id,
            'status': self.status,
            'date_matched': self.date_matched.isoformat(),
            'notes': self.notes
        }
