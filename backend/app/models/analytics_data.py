from datetime import datetime

from .. import db


class AnalyticsData(db.Model):
    __tablename__ = "analytics_data"
    __table_args__ = (
        db.UniqueConstraint("website_id", "date", name="uix_website_date"),
    )

    id = db.Column(db.Integer, primary_key=True)
    website_id = db.Column(db.Integer, db.ForeignKey("websites.id"), nullable=False)
    date = db.Column(db.Date, nullable=False)
    sessions = db.Column(db.Integer, default=0)
    users = db.Column(db.Integer, default=0)
    pageviews = db.Column(db.Integer, default=0)
    bounce_rate = db.Column(db.Float, default=0)
    avg_session_duration = db.Column(db.Float, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

