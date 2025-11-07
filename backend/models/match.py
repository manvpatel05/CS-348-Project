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

    def to_dict(self, include_details=False):
        result = {
            'match_id': self.match_id,
            'report_id': self.report_id,
            'reporter_id': self.reporter_id,
            'claimer_id': self.claimer_id,
            'status': self.status,
            'date_matched': self.date_matched.isoformat(),
            'notes': self.notes
        }

        # Include detailed information (report, item, and contact info)
        if include_details:
            # Include report and item details
            if self.report:
                result['report'] = self.report.to_dict(include_item=True, include_user=False)

            # Include contact info for both users when match is confirmed
            show_contacts = self.status == 'confirmed'

            if self.reporter:
                result['reporter'] = {
                    'id': self.reporter.id,
                    'first_name': self.reporter.first_name,
                    'last_name': self.reporter.last_name,
                    'username': self.reporter.username,
                }
                if show_contacts:
                    result['reporter']['email'] = self.reporter.email

            if self.claimer:
                result['claimer'] = {
                    'id': self.claimer.id,
                    'first_name': self.claimer.first_name,
                    'last_name': self.claimer.last_name,
                    'username': self.claimer.username,
                }
                if show_contacts:
                    result['claimer']['email'] = self.claimer.email

        return result
