"""
VidyaSetu – Application Factory.

Usage:
    from app import create_app
    app = create_app()          # development
    app = create_app("testing") # testing
"""
from __future__ import annotations

import logging
import os
from logging.handlers import RotatingFileHandler

from flask import Flask, render_template

from config import get_config
from extensions import db, login_manager, migrate, csrf


def create_app(env: str | None = None) -> Flask:
    """Create and configure the Flask application."""
    app = Flask(
        __name__,
        template_folder="templates",
        static_folder="../static",
        static_url_path="/static",
    )

    # ── Configuration ─────────────────────────────────────────────────────────
    cfg = get_config(env)
    app.config.from_object(cfg)

    # ── Extensions ────────────────────────────────────────────────────────────
    db.init_app(app)
    login_manager.init_app(app)
    migrate.init_app(app, db)
    csrf.init_app(app)

    # ── User loader (Flask-Login) ──────────────────────────────────────────────
    from app.models.user import User

    @login_manager.user_loader
    def load_user(user_id: str):
        return db.session.get(User, int(user_id))

    # ── Blueprints ────────────────────────────────────────────────────────────
    from app.routes.public import public_bp
    from app.routes.auth import auth_bp
    from app.routes.student import student_bp
    from app.routes.staff import staff_bp

    app.register_blueprint(public_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(student_bp)
    app.register_blueprint(staff_bp)

    # ── Error handlers ────────────────────────────────────────────────────────
    @app.errorhandler(403)
    def forbidden(e):
        return render_template("errors/403.html"), 403

    @app.errorhandler(404)
    def not_found(e):
        return render_template("errors/404.html"), 404

    @app.errorhandler(413)
    def request_too_large(e):
        return render_template("errors/413.html"), 413

    @app.errorhandler(500)
    def internal_error(e):
        db.session.rollback()
        return render_template("errors/500.html"), 500

    # ── Template context processors ───────────────────────────────────────────
    @app.context_processor
    def inject_globals():
        from flask_login import current_user
        return {
            "app_name": app.config.get("APP_NAME", "VidyaSetu"),
            "current_user": current_user,
        }

    # ── Logging ───────────────────────────────────────────────────────────────
    _configure_logging(app)

    # ── Storage directories ───────────────────────────────────────────────────
    _ensure_storage_dirs(app)

    return app


def _configure_logging(app: Flask) -> None:
    """Set up file and console logging."""
    log_level = getattr(logging, app.config.get("LOG_LEVEL", "INFO").upper(), logging.INFO)
    log_file = app.config.get("LOG_FILE", "logs/vidyasetu.log")

    # Ensure logs directory exists
    os.makedirs(os.path.dirname(log_file), exist_ok=True)

    formatter = logging.Formatter(
        "[%(asctime)s] %(levelname)s in %(module)s: %(message)s"
    )

    # Rotating file handler – 10 MB per file, keep 5 backups
    file_handler = RotatingFileHandler(log_file, maxBytes=10_485_760, backupCount=5)
    file_handler.setFormatter(formatter)
    file_handler.setLevel(log_level)

    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    console_handler.setLevel(log_level)

    app.logger.addHandler(file_handler)
    app.logger.addHandler(console_handler)
    app.logger.setLevel(log_level)


def _ensure_storage_dirs(app: Flask) -> None:
    """Create storage subdirectories if they don't exist."""
    base = app.config.get("STORAGE_PATH", "storage")
    for sub in ("ebooks", "videos", "audio", "thumbnails", "profiles", "worksheets"):
        os.makedirs(os.path.join(base, sub), exist_ok=True)
