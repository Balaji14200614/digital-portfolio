"""
Application configuration.

Reads sensitive values from environment variables where possible so the
same codebase can move from local SQLite development to a MySQL-backed
production deployment (e.g. on Render) without code changes.
"""

import os
from dotenv import load_dotenv

load_dotenv()


BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    """Base configuration shared by every environment."""

    SECRET_KEY = os.environ.get("SECRET_KEY")

    # --- Database -----------------------------------------------------
    # Defaults to a local SQLite file. To move to MySQL later, set the
    # DATABASE_URL environment variable to something like:
    #   mysql+pymysql://user:password@host:3306/ems_db
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL", f"sqlite:///{os.path.join(BASE_DIR, 'database', 'employee.db')}"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # --- Pagination -----------------------------------------------------
    EMPLOYEES_PER_PAGE = 10

    # --- Security -------------------------------------------------------
    WTF_CSRF_ENABLED = True
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    PERMANENT_SESSION_LIFETIME = 60 * 60 * 8  # 8 hours

    # --- Default admin (used only when seeding an empty database) ------
    DEFAULT_ADMIN_USERNAME = os.environ.get("DEFAULT_ADMIN_USERNAME", "")
    DEFAULT_ADMIN_PASSWORD = os.environ.get("DEFAULT_ADMIN_PASSWORD", "")


class DevelopmentConfig(Config):
    DEBUG = True


class ProductionConfig(Config):
    DEBUG = False
    SESSION_COOKIE_SECURE = True


config_by_name = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "default": DevelopmentConfig,
}
