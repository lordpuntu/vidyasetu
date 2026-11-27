"""
VidyaSetu – Configuration
Supports Development, Testing and Production environments.
"""
import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    """Base configuration shared across all environments."""

    # ── Flask core ────────────────────────────────────────────────────────────
    SECRET_KEY = os.environ.get("SECRET_KEY", "change-this-secret-key-in-production")
    APP_NAME = os.environ.get("APP_NAME", "VidyaSetu")

    # ── Database ──────────────────────────────────────────────────────────────
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL",
        "mysql+pymysql://root:password@localhost:3306/vidyasetu?charset=utf8mb4",
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # ── File uploads ──────────────────────────────────────────────────────────
    MAX_CONTENT_LENGTH = int(os.environ.get("MAX_CONTENT_LENGTH", 52_428_800))  # 50 MB
    STORAGE_PATH = os.environ.get("STORAGE_PATH", "storage")
    ALLOWED_DOCUMENT_EXTENSIONS = {"pdf", "doc", "docx"}
    ALLOWED_IMAGE_EXTENSIONS = {"jpg", "jpeg", "png", "gif", "webp"}
    ALLOWED_VIDEO_EXTENSIONS = {"mp4", "webm"}
    ALLOWED_AUDIO_EXTENSIONS = {"mp3", "wav", "ogg"}

    # ── Session security ──────────────────────────────────────────────────────
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    PERMANENT_SESSION_LIFETIME = 86_400  # 24 hours in seconds
    WTF_CSRF_ENABLED = True

    # ── Login security ────────────────────────────────────────────────────────
    LOGIN_MAX_ATTEMPTS = int(os.environ.get("LOGIN_MAX_ATTEMPTS", 5))
    LOGIN_LOCKOUT_MINUTES = int(os.environ.get("LOGIN_LOCKOUT_MINUTES", 15))
    PASSWORD_RESET_EXPIRY_HOURS = int(os.environ.get("PASSWORD_RESET_EXPIRY_HOURS", 24))

    # ── Email ─────────────────────────────────────────────────────────────────
    MAIL_SERVER = os.environ.get("MAIL_SERVER", "smtp.gmail.com")
    MAIL_PORT = int(os.environ.get("MAIL_PORT", 587))
    MAIL_USE_TLS = os.environ.get("MAIL_USE_TLS", "1") == "1"
    MAIL_USERNAME = os.environ.get("MAIL_USERNAME", "")
    MAIL_PASSWORD = os.environ.get("MAIL_PASSWORD", "")
    MAIL_DEFAULT_SENDER = os.environ.get("MAIL_DEFAULT_SENDER", "VidyaSetu <noreply@vidyasetu.in>")

    # ── AI providers ──────────────────────────────────────────────────────────
    AI_PROVIDER = os.environ.get("AI_PROVIDER", "openai")
    OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "")
    OPENAI_MODEL = os.environ.get("OPENAI_MODEL", "gpt-4o-mini")
    AI_MAX_TOKENS = int(os.environ.get("AI_MAX_TOKENS", 1500))
    AI_REQUEST_TIMEOUT = int(os.environ.get("AI_REQUEST_TIMEOUT", 30))

    # ── TTS / STT ─────────────────────────────────────────────────────────────
    TTS_PROVIDER = os.environ.get("TTS_PROVIDER", "google")
    STT_PROVIDER = os.environ.get("STT_PROVIDER", "google")
    GOOGLE_TTS_API_KEY = os.environ.get("GOOGLE_TTS_API_KEY", "")
    GOOGLE_STT_API_KEY = os.environ.get("GOOGLE_STT_API_KEY", "")

    # ── Logging ───────────────────────────────────────────────────────────────
    LOG_LEVEL = os.environ.get("LOG_LEVEL", "INFO")
    LOG_FILE = os.environ.get("LOG_FILE", "logs/vidyasetu.log")


class DevelopmentConfig(Config):
    """Development-specific configuration."""
    DEBUG = True
    SESSION_COOKIE_SECURE = False
    SQLALCHEMY_ECHO = False  # Set True to log SQL queries


class TestingConfig(Config):
    """Testing-specific configuration."""
    TESTING = True
    DEBUG = True
    WTF_CSRF_ENABLED = False  # Disable CSRF for testing
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"  # Use SQLite for fast unit tests
    # Note: Integration tests use the actual MySQL database
    SERVER_NAME = "localhost"


class ProductionConfig(Config):
    """Production-specific configuration."""
    DEBUG = False
    SESSION_COOKIE_SECURE = True
    SESSION_COOKIE_SAMESITE = "Strict"
    SQLALCHEMY_ECHO = False


config_map = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
}


def get_config(env: str | None = None) -> type[Config]:
    """Return the appropriate configuration class."""
    env = env or os.environ.get("FLASK_ENV", "development")
    return config_map.get(env, DevelopmentConfig)
