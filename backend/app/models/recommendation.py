from datetime import datetime

from .. import db


class Recommendation(db.Model):
    __tablename__ = "recommendations"

    id = db.Column(db.Integer, primary_key=True)
    website_id = db.Column(db.Integer, db.ForeignKey("websites.id"), nullable=False)
    title = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text)
    priority = db.Column(db.String(20))
    category = db.Column(db.String(50))
    estimated_impact = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

