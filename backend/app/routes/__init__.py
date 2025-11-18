from .analytics import analytics_bp
from .auth import auth_bp
from .recommendations import recommendations_bp
from .search_console import search_console_bp
from .websites import websites_bp

__all__ = [
    "auth_bp",
    "analytics_bp",
    "search_console_bp",
    "recommendations_bp",
    "websites_bp",
]

