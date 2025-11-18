from __future__ import annotations

from datetime import datetime

from flask import Blueprint, jsonify, request
from flask_login import current_user, login_required

from .. import db
from ..models.analytics_data import AnalyticsData
from ..models.website import Website
from ..services import data_processor
from ..services.google_analytics import (
    fetch_top_pages as ga_fetch_top_pages,
    fetch_traffic_data,
    fetch_traffic_sources,
)
from ..utils.decorators import api_route
from ..utils.helpers import decrypt_value, parse_date_range

analytics_bp = Blueprint("analytics", __name__)


def _get_website(website_id: int) -> Website:
    website = Website.query.filter_by(id=website_id, user_id=current_user.id).first()
    if not website:
        raise ValueError("Website not found.")
    if not website.ga4_property_id:
        raise ValueError("GA4 property ID is not configured.")
    return website


def _get_refresh_token() -> str:
    token = decrypt_value(current_user.google_refresh_token)
    if not token:
        raise ValueError("Missing Google refresh token.")
    return token


@analytics_bp.route("/traffic", methods=["GET"])
@login_required
@api_route
def traffic():
    website_id = int(request.args.get("website_id", 0))
    start_date = request.args.get("start_date")
    end_date = request.args.get("end_date")
    start, end = parse_date_range(start_date, end_date)

    website = _get_website(website_id)
    refresh_token = _get_refresh_token()

    raw_report = fetch_traffic_data(
        refresh_token,
        website.ga4_property_id,
        start.strftime("%Y-%m-%d"),
        end.strftime("%Y-%m-%d"),
    )
    rows = []
    for row in raw_report["rows"]:
        row_copy = row.copy()
        if "date" in row_copy:
            row_copy["date"] = datetime.strptime(row_copy["date"], "%Y%m%d").strftime(
                "%Y-%m-%d"
            )
        rows.append(row_copy)

    summary = data_processor.summarize_traffic(raw_report["rows"])
    return jsonify({"traffic_summary": summary, "rows": rows})


@analytics_bp.route("/pages", methods=["GET"])
@login_required
@api_route
def top_pages():
    website_id = int(request.args.get("website_id", 0))
    start_date = request.args.get("start_date")
    end_date = request.args.get("end_date")
    start, end = parse_date_range(start_date, end_date)

    website = _get_website(website_id)
    refresh_token = _get_refresh_token()
    pages = ga_fetch_top_pages(
        refresh_token,
        website.ga4_property_id,
        start.strftime("%Y-%m-%d"),
        end.strftime("%Y-%m-%d"),
    )
    return jsonify({"top_pages": pages})


@analytics_bp.route("/sources", methods=["GET"])
@login_required
@api_route
def traffic_sources():
    website_id = int(request.args.get("website_id", 0))
    start_date = request.args.get("start_date")
    end_date = request.args.get("end_date")
    start, end = parse_date_range(start_date, end_date)

    website = _get_website(website_id)
    refresh_token = _get_refresh_token()
    sources = fetch_traffic_sources(
        refresh_token,
        website.ga4_property_id,
        start.strftime("%Y-%m-%d"),
        end.strftime("%Y-%m-%d"),
    )
    return jsonify({"traffic_sources": sources})


@analytics_bp.route("/sync", methods=["POST"])
@login_required
@api_route
def sync_data():
    payload = request.get_json() or {}
    website_id = int(payload.get("website_id", 0))
    start_date = payload.get("start_date")
    end_date = payload.get("end_date")
    start, end = parse_date_range(start_date, end_date)

    website = _get_website(website_id)
    refresh_token = _get_refresh_token()

    report = fetch_traffic_data(
        refresh_token,
        website.ga4_property_id,
        start.strftime("%Y-%m-%d"),
        end.strftime("%Y-%m-%d"),
    )
    for row in report["rows"]:
        parsed_date = datetime.strptime(row["date"], "%Y%m%d").date()
        entry = AnalyticsData.query.filter_by(
            website_id=website.id,
            date=parsed_date,
        ).first()
        if not entry:
            entry = AnalyticsData(website_id=website.id, date=parsed_date)
        entry.sessions = row.get("sessions", 0)
        entry.users = row.get("totalUsers", 0)
        entry.pageviews = row.get("screenPageViews", 0)
        entry.bounce_rate = row.get("bounceRate", 0)
        entry.avg_session_duration = row.get("averageSessionDuration", 0)
        db.session.add(entry)
    db.session.commit()
    return jsonify({"message": "Analytics data synced"})

