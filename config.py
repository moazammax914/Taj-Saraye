"""Application configuration.

Secrets and environment-specific values come from environment variables so
that nothing sensitive is committed to source control (OWASP A05/A07).
"""
import os
from datetime import timedelta

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-only-change-me")
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL", "sqlite:///" + os.path.join(BASE_DIR, "instance", "restaurant.db")
    ).replace("postgres://", "postgresql://", 1)
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Session / cookie hardening
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = os.environ.get("FLASK_ENV") == "production"
    REMEMBER_COOKIE_HTTPONLY = True
    REMEMBER_COOKIE_SECURE = SESSION_COOKIE_SECURE
    PERMANENT_SESSION_LIFETIME = timedelta(hours=8)

    # Business rules
    RESTAURANT_NAME = "Taj Saraye"
    RESTAURANT_ADDRESS = ["Jhelum", "Punjab", "Pakistan"]
    RESTAURANT_PHONE = "07346746254"
    CURRENCY_SYMBOL = "£"
    OPENING_SLOTS = [f"{h:02d}:{m:02d}" for h in range(12, 22) for m in (0, 30)]
    RESERVATION_MINUTES = 90
    MAX_PARTY_SIZE = 12
    MAX_ADVANCE_DAYS = 60
    MAX_ITEM_QUANTITY = 20


class TestConfig(Config):
    TESTING = True
    SECRET_KEY = "test-secret"
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    WTF_CSRF_ENABLED = False
    SESSION_COOKIE_SECURE = False
    REMEMBER_COOKIE_SECURE = False
