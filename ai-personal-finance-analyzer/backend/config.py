import os
from datetime import timedelta


def normalize_database_url(url):
    if url.startswith("postgres://"):
        return "postgresql+psycopg://" + url[len("postgres://"):]
    if url.startswith("postgresql://"):
        return "postgresql+psycopg://" + url[len("postgresql://"):]
    if url.startswith("postgresql+psycopg2://"):
        return "postgresql+psycopg://" + url[len("postgresql+psycopg2://"):]
    return url


def database_url_from_environment(environ=None):
    environ = os.environ if environ is None else environ
    url = environ.get("DATABASE_URL")
    if url:
        return normalize_database_url(url)
    if environ.get("RENDER") or environ.get("APP_ENV", "").lower() == "production":
        raise RuntimeError("DATABASE_URL must be configured in production.")
    return "sqlite:///finance.db"


class Config:
    IS_PRODUCTION = bool(os.getenv("RENDER")) or os.getenv("APP_ENV", "").lower() == "production"
    SECRET_KEY = os.getenv("SECRET_KEY", "local-development-secret-change-me")
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", SECRET_KEY)
    SQLALCHEMY_DATABASE_URI = database_url_from_environment()
    SQLALCHEMY_ENGINE_OPTIONS = {
        "pool_pre_ping": True,
        "pool_recycle": 300,
    }
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    CORS_ORIGINS = os.getenv("CORS_ORIGINS", "http://localhost:5173")
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(
        seconds=int(os.getenv("JWT_ACCESS_TOKEN_EXPIRES_SECONDS", "28800"))
    )
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
