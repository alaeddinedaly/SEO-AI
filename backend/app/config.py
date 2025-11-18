import os
from datetime import timedelta

from dotenv import load_dotenv

load_dotenv()


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key-change-in-production")
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL",
        "postgresql://root:root@localhost:5432/seo_ia",
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # OAuth / Google
    GOOGLE_CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID")
    GOOGLE_CLIENT_SECRET = os.getenv("GOOGLE_CLIENT_SECRET")
    GOOGLE_REDIRECT_URI = os.getenv(
        "GOOGLE_REDIRECT_URI",
        "http://localhost:5000/auth/callback",
    )
    GOOGLE_SCOPES = [
        "https://www.googleapis.com/auth/analytics.readonly",
        "https://www.googleapis.com/auth/webmasters.readonly",
        "openid",
        "https://www.googleapis.com/auth/userinfo.email",
    ]

    # Tokens
    REMEMBER_COOKIE_DURATION = timedelta(days=30)

    # AI (Gemini)
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

    # CORS
    CORS_ORIGINS = os.getenv(
        "CORS_ORIGINS",
        "http://localhost:5173,http://localhost:3000",
    ).split(",")

    # Cache TTLs (seconds)
    CACHE_TTL_ANALYTICS = int(os.getenv("CACHE_TTL_ANALYTICS", 3600))
    CACHE_TTL_SEARCH_CONSOLE = int(os.getenv("CACHE_TTL_SEARCH_CONSOLE", 7200))
    CACHE_TTL_RECOMMENDATIONS = int(os.getenv("CACHE_TTL_RECOMMENDATIONS", 86400))


class TestConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"

