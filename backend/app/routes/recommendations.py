from __future__ import annotations

from flask import Blueprint, jsonify, request
from flask_login import current_user, login_required

from .. import db
from ..models.recommendation import Recommendation
from ..models.website import Website
from ..services.ai_recommendations import generate_seo_recommendations
from ..services.data_processor import normalize_search_console_rows, summarize_traffic
from ..services.google_analytics import (
    fetch_top_pages as ga_fetch_top_pages,
    fetch_traffic_data,
    fetch_traffic_sources,
)
from ..services.google_search_console import fetch_top_queries
from ..utils.decorators import api_route
from ..utils.helpers import decrypt_value, parse_date_range

recommendations_bp = Blueprint("recommendations", __name__)


def _get_website(website_id: int) -> Website:
    website = Website.query.filter_by(id=website_id, user_id=current_user.id).first()
    if not website:
        raise ValueError("Website not found.")
    return website


def _refresh_token() -> str:
    token = decrypt_value(current_user.google_refresh_token)
    if not token:
        raise ValueError("Missing Google refresh token.")
    return token


@recommendations_bp.route("", methods=["GET"])
@login_required
@api_route
def list_recommendations():
    website_id = int(request.args.get("website_id", 0))
    website = _get_website(website_id)
    records = (
        Recommendation.query.filter_by(website_id=website.id)
        .order_by(Recommendation.created_at.desc())
        .limit(20)
        .all()
    )
    data = [
        {
            "id": rec.id,
            "title": rec.title,
            "description": rec.description,
            "priority": rec.priority,
            "category": rec.category,
            "estimated_impact": rec.estimated_impact,
        }
        for rec in records
    ]
    return jsonify({"recommendations": data})


@recommendations_bp.route("/generate", methods=["POST"])
@login_required
@api_route
def generate():
    payload = request.get_json() or {}
    website_id = int(payload.get("website_id", 0))
    start_date = payload.get("start_date")
    end_date = payload.get("end_date")
    start, end = parse_date_range(start_date, end_date)
    website = _get_website(website_id)
    refresh_token = _refresh_token()

    ga_report = fetch_traffic_data(
        refresh_token,
        website.ga4_property_id,
        start.strftime("%Y-%m-%d"),
        end.strftime("%Y-%m-%d"),
    )
    top_pages = ga_fetch_top_pages(
        refresh_token,
        website.ga4_property_id,
        start.strftime("%Y-%m-%d"),
        end.strftime("%Y-%m-%d"),
    )
    traffic_sources = fetch_traffic_sources(
        refresh_token,
        website.ga4_property_id,
        start.strftime("%Y-%m-%d"),
        end.strftime("%Y-%m-%d"),
    )
    sc_keywords = fetch_top_queries(
        refresh_token,
        website.search_console_property_url,
        start.strftime("%Y-%m-%d"),
        end.strftime("%Y-%m-%d"),
    )
    formatted_keywords = normalize_search_console_rows(sc_keywords)
    analytics_payload = {
        "traffic_summary": summarize_traffic(ga_report["rows"]),
        "top_pages": [
            {
                "page": row.get("pagePath"),
                "views": row.get("screenPageViews"),
                "bounce_rate": row.get("bounceRate"),
            }
            for row in top_pages
        ],
        "traffic_sources": [
            {
                "source": row.get("sessionSource"),
                "medium": row.get("sessionMedium"),
                "sessions": row.get("sessions"),
                "percentage": row.get("percentage"),
            }
            for row in traffic_sources
        ],
    }
    search_console_payload = {"top_keywords": formatted_keywords}

    recommendations = generate_seo_recommendations(
        analytics_payload,
        search_console_payload,
    )
    Recommendation.query.filter_by(website_id=website.id).delete()
    for rec in recommendations:
        record = Recommendation(
            website_id=website.id,
            title=rec.get("title"),
            description=rec.get("description"),
            priority=rec.get("priority"),
            category=rec.get("category"),
            estimated_impact=rec.get("estimated_impact"),
        )
        db.session.add(record)
    db.session.commit()
    return jsonify({"recommendations": recommendations})

