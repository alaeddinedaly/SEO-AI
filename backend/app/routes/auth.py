from __future__ import annotations

from flask import Blueprint, current_app, jsonify, redirect, request, session, url_for
from flask_login import current_user, login_required, login_user, logout_user
from google_auth_oauthlib.flow import Flow

from .. import db
from ..models.user import User
from ..utils.decorators import api_route
from ..utils.helpers import encrypt_value

auth_bp = Blueprint("auth", __name__)


def build_flow() -> Flow:
    flow = Flow.from_client_config(
        {
            "web": {
                "client_id": current_app.config["GOOGLE_CLIENT_ID"],
                "client_secret": current_app.config["GOOGLE_CLIENT_SECRET"],
                "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                "token_uri": "https://oauth2.googleapis.com/token",
            }
        },
        scopes=current_app.config["GOOGLE_SCOPES"],
    )
    flow.redirect_uri = current_app.config["GOOGLE_REDIRECT_URI"]
    return flow


@auth_bp.route("/register", methods=["POST"])
@api_route
def register():
    data = request.get_json() or {}
    email = data.get("email")
    password = data.get("password")
    if not email or not password:
        raise ValueError("Email and password are required.")
    if User.query.filter_by(email=email).first():
        raise ValueError("User already exists.")
    user = User(email=email)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()
    login_user(user)
    return jsonify({"message": "Registration successful", "user": {"email": user.email}})


@auth_bp.route("/login", methods=["POST"])
@api_route
def login():
    data = request.get_json() or {}
    email = data.get("email")
    password = data.get("password")
    user = User.query.filter_by(email=email).first()
    if not user or not user.check_password(password):
        raise ValueError("Invalid credentials.")
    login_user(user, remember=True)
    return jsonify({"message": "Login successful", "user": {"email": user.email}})


@auth_bp.route("/google", methods=["GET"])
@api_route
def google_oauth():
    flow = build_flow()
    authorization_url, state = flow.authorization_url(
        access_type="offline",
        include_granted_scopes="true",
        prompt="consent",
    )
    session["oauth_state"] = state
    return jsonify({"auth_url": authorization_url})


@auth_bp.route("/callback", methods=["GET"])
def oauth_callback():
    state = session.get("oauth_state")
    flow = build_flow()
    flow.fetch_token(authorization_response=request.url)
    credentials = flow.credentials
    if not credentials.refresh_token:
        return jsonify({"error": "Missing refresh token"}), 400

    email = credentials.id_token.get("email")
    if not email:
        return jsonify({"error": "Unable to retrieve email"}), 400

    user = User.query.filter_by(email=email).first()
    if not user:
        user = User(email=email)
        db.session.add(user)

    user.google_refresh_token = encrypt_value(credentials.refresh_token)
    db.session.commit()
    login_user(user, remember=True)
    return redirect(current_app.config.get("FRONTEND_REDIRECT_URL", "http://localhost:5173"))


@auth_bp.route("/logout", methods=["POST"])
@api_route
def logout():
    logout_user()
    return jsonify({"message": "Logged out"})


@auth_bp.route("/me", methods=["GET"])
@login_required
def me():
    return jsonify({"email": current_user.email})

