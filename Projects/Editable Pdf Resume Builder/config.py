"""Application configuration. Values come from environment variables / .env."""
import os
import secrets
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")


def _bool(name, default=False):
    return os.environ.get(name, str(default)).strip().lower() in ("1", "true", "yes", "on")


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY") or ""
    SECRET_KEY_FROM_ENV = bool(os.environ.get("SECRET_KEY"))
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL") or (
        "sqlite:///" + str((BASE_DIR / "instance" / "resume_builder.db").as_posix())
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Sessions / cookies
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = _bool("SESSION_COOKIE_SECURE", False)
    REMEMBER_COOKIE_HTTPONLY = True
    REMEMBER_COOKIE_SAMESITE = "Lax"
    REMEMBER_COOKIE_SECURE = _bool("SESSION_COOKIE_SECURE", False)
    PERMANENT_SESSION_LIFETIME = 60 * 60 * 24 * 7  # seconds

    # CSRF
    WTF_CSRF_ENABLED = True
    WTF_CSRF_TIME_LIMIT = 60 * 60 * 8

    # Passwords
    PASSWORD_HASH_METHOD = "pbkdf2:sha256"

    # Request size limit (resume payloads are small JSON documents)
    MAX_CONTENT_LENGTH = 1 * 1024 * 1024

    MAX_RESUMES_PER_USER = int(os.environ.get("MAX_RESUMES_PER_USER", "50"))
    DEBUG = False
    TESTING = False


class DevelopmentConfig(Config):
    DEBUG = _bool("FLASK_DEBUG", True)


class ProductionConfig(Config):
    DEBUG = False
    SESSION_COOKIE_SECURE = _bool("SESSION_COOKIE_SECURE", True)
    REMEMBER_COOKIE_SECURE = _bool("SESSION_COOKIE_SECURE", True)


class TestingConfig(Config):
    TESTING = True
    SECRET_KEY = "test-secret-key"
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    WTF_CSRF_ENABLED = False
    PASSWORD_HASH_METHOD = "pbkdf2:sha256:1000"


CONFIGS = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "testing": TestingConfig,
}


def get_config(name=None):
    name = name or os.environ.get("FLASK_CONFIG", "development")
    return CONFIGS.get(name, DevelopmentConfig)


def ensure_secret_key(app):
    """Use an environment secret; fall back to a random per-process key in dev."""
    if app.config.get("SECRET_KEY"):
        return
    if os.environ.get("FLASK_CONFIG") == "production":
        raise RuntimeError("SECRET_KEY must be set in the environment for production.")
    app.config["SECRET_KEY"] = secrets.token_hex(32)
    app.logger.warning(
        "SECRET_KEY not set - using a random key. Sessions reset on restart. "
        "Copy .env.example to .env and set SECRET_KEY."
    )
