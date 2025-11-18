from __future__ import annotations

from flask import Blueprint, jsonify, request
from flask_login import current_user, login_required

from .. import db
from ..models.website import Website
from ..utils.decorators import api_route

websites_bp = Blueprint("websites", __name__)


@websites_bp.route("", methods=["GET"])
@login_required
@api_route
def list_websites():
    """Get all websites for the current user."""
    websites = Website.query.filter_by(user_id=current_user.id).all()
    data = [
        {
            "id": w.id,
            "domain": w.domain,
            "ga4_property_id": w.ga4_property_id,
            "search_console_property_url": w.search_console_property_url,
            "is_active": w.is_active,
            "created_at": w.created_at.isoformat() if w.created_at else None,
        }
        for w in websites
    ]
    return jsonify({"websites": data})


@websites_bp.route("", methods=["POST"])
@login_required
@api_route
def create_website():
    """Create a new website."""
    data = request.get_json() or {}
    domain = data.get("domain")
    if not domain:
        raise ValueError("Domain is required.")
    
    # Check if domain already exists for this user
    existing = Website.query.filter_by(
        user_id=current_user.id, domain=domain
    ).first()
    if existing:
        raise ValueError("Website with this domain already exists.")
    
    website = Website(
        user_id=current_user.id,
        domain=domain,
        ga4_property_id=data.get("ga4_property_id"),
        search_console_property_url=data.get("search_console_property_url"),
        is_active=data.get("is_active", True),
    )
    db.session.add(website)
    db.session.commit()
    
    return jsonify({
        "message": "Website created successfully",
        "website": {
            "id": website.id,
            "domain": website.domain,
            "ga4_property_id": website.ga4_property_id,
            "search_console_property_url": website.search_console_property_url,
        },
    }), 201


@websites_bp.route("/<int:website_id>", methods=["PUT"])
@login_required
@api_route
def update_website(website_id: int):
    """Update a website."""
    website = Website.query.filter_by(
        id=website_id, user_id=current_user.id
    ).first()
    if not website:
        raise ValueError("Website not found.")
    
    data = request.get_json() or {}
    if "domain" in data:
        website.domain = data["domain"]
    if "ga4_property_id" in data:
        website.ga4_property_id = data["ga4_property_id"]
    if "search_console_property_url" in data:
        website.search_console_property_url = data["search_console_property_url"]
    if "is_active" in data:
        website.is_active = data["is_active"]
    
    db.session.commit()
    
    return jsonify({
        "message": "Website updated successfully",
        "website": {
            "id": website.id,
            "domain": website.domain,
            "ga4_property_id": website.ga4_property_id,
            "search_console_property_url": website.search_console_property_url,
            "is_active": website.is_active,
        },
    })


@websites_bp.route("/<int:website_id>", methods=["DELETE"])
@login_required
@api_route
def delete_website(website_id: int):
    """Delete a website."""
    website = Website.query.filter_by(
        id=website_id, user_id=current_user.id
    ).first()
    if not website:
        raise ValueError("Website not found.")
    
    db.session.delete(website)
    db.session.commit()
    
    return jsonify({"message": "Website deleted successfully"})

