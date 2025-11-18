from __future__ import annotations

from flask import Blueprint, jsonify, request
from flask_login import current_user, login_required

from ..models.search_console_data import SearchConsoleData
from ..models.website import Website
from ..services.data_processor import normalize_search_console_rows
from ..services.google_search_console import (
    fetch_indexing_status,
    fetch_search_analytics,
    fetch_top_pages as sc_fetch_top_pages,
    fetch_top_queries,
)
from ..utils.decorators import api_route
from ..utils.helpers import decrypt_value, parse_date_range
from .. import db

search_console_bp = Blueprint("search_console", __name__)


def _get_site(website_id: int) -> Website:
    website = Website.query.filter_by(id=website_id, user_id=current_user.id).first()
    if not website or not website.search_console_property_url:
        raise ValueError("Search Console property not configured.")
    return website


def _refresh_token() -> str:
    token = decrypt_value(current_user.google_refresh_token)
    if not token:
        raise ValueError("Missing Google refresh token.")
    return token


@search_console_bp.route("/keywords", methods=["GET"])
@login_required
@api_route
def keywords():
    website_id = int(request.args.get("website_id", 0))
    start_date = request.args.get("start_date")
    end_date = request.args.get("end_date")
    start, end = parse_date_range(start_date, end_date)
    website = _get_site(website_id)

    rows = fetch_top_queries(
        _refresh_token(),
        website.search_console_property_url,
        start.strftime("%Y-%m-%d"),
        end.strftime("%Y-%m-%d"),
    )
    normalized = normalize_search_console_rows(rows)
    for row in normalized:
        entry = SearchConsoleData.query.filter_by(
            website_id=website.id,
            date=start,
            query=row["query"],
        ).first()
        if not entry:
            entry = SearchConsoleData(
                website_id=website.id,
                date=start,
                query=row["query"],
            )
        entry.clicks = row["clicks"]
        entry.impressions = row["impressions"]
        entry.ctr = row["ctr"]
        entry.position = row["position"]
        db.session.add(entry)
    db.session.commit()
    return jsonify({"keywords": normalized})


@search_console_bp.route("/pages", methods=["GET"])
@login_required
@api_route
def pages():
    website_id = int(request.args.get("website_id", 0))
    start_date = request.args.get("start_date")
    end_date = request.args.get("end_date")
    start, end = parse_date_range(start_date, end_date)
    website = _get_site(website_id)
    rows = sc_fetch_top_pages(
        _refresh_token(),
        website.search_console_property_url,
        start.strftime("%Y-%m-%d"),
        end.strftime("%Y-%m-%d"),
    )
    return jsonify({"pages": rows})


@search_console_bp.route("/indexing", methods=["GET"])
@login_required
@api_route
def indexing():
    website_id = int(request.args.get("website_id", 0))
    website = _get_site(website_id)
    status = fetch_indexing_status(_refresh_token(), website.search_console_property_url)
    return jsonify({"status": status})

