from datetime import datetime

from .. import db


class SearchConsoleData(db.Model):
    __tablename__ = "search_console_data"
    __table_args__ = (
        db.UniqueConstraint(
            "website_id",
            "date",
            "query",
            name="uix_search_console_unique",
        ),
    )

    id = db.Column(db.Integer, primary_key=True)
    website_id = db.Column(db.Integer, db.ForeignKey("websites.id"), nullable=False)
    date = db.Column(db.Date, nullable=False)
    query = db.Column(db.String(500))
    clicks = db.Column(db.Integer, default=0)
    impressions = db.Column(db.Integer, default=0)
    ctr = db.Column(db.Float, default=0)
    position = db.Column(db.Float, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

