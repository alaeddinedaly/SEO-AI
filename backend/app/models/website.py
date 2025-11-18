from datetime import datetime

from .. import db


class Website(db.Model):
    __tablename__ = "websites"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    domain = db.Column(db.String(255), nullable=False)
    ga4_property_id = db.Column(db.String(255))
    search_console_property_url = db.Column(db.String(255))
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
    )

    analytics_data = db.relationship(
        "AnalyticsData",
        backref="website",
        lazy=True,
        cascade="all, delete-orphan",
    )

