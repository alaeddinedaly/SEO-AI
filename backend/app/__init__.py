from flask import Flask
from flask_cors import CORS
from flask_login import LoginManager
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy

from .config import Config

db = SQLAlchemy()
migrate = Migrate()
login_manager = LoginManager()


def create_app(config_class: type[Config] = Config) -> Flask:
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)

    CORS(
        app,
        resources={r"/api/*": {"origins": app.config.get("CORS_ORIGINS", [])}},
        supports_credentials=True,
    )

    # Import models to register with SQLAlchemy
    with app.app_context():
        from .models import analytics_data, recommendation, search_console_data, user, website  # noqa: F401

        db.create_all()

    from .routes import (
        analytics_bp,
        auth_bp,
        recommendations_bp,
        search_console_bp,
        websites_bp,
    )

    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(analytics_bp, url_prefix="/api/analytics")
    app.register_blueprint(search_console_bp, url_prefix="/api/search-console")
    app.register_blueprint(recommendations_bp, url_prefix="/api/recommendations")
    app.register_blueprint(websites_bp, url_prefix="/api/websites")

    login_manager.login_view = "auth.login"

    return app


@login_manager.user_loader
def load_user(user_id: str):
    from .models.user import User

    if user_id is None:
        return None
    return User.query.get(int(user_id))

