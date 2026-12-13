import os
from urllib.parse import quote_plus
from dotenv import load_dotenv

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
load_dotenv(os.path.join(BASE_DIR, ".env"))


def build_mysql_uri(database_name: str | None = None) -> str:
    """Build a SQLAlchemy MySQL+PyMySQL connection URI from environment variables."""
    host = os.getenv("MYSQL_HOST", "localhost")
    port = os.getenv("MYSQL_PORT", "3306")
    user = quote_plus(os.getenv("MYSQL_USER", "root"))
    password = quote_plus(os.getenv("MYSQL_PASSWORD", ""))
    db_name = database_name or os.getenv("MYSQL_DATABASE", "fleetflow")
    return f"mysql+pymysql://{user}:{password}@{host}:{port}/{db_name}?charset=utf8mb4"


class Config:
    """Base application configuration loaded from .env."""

    SECRET_KEY = os.getenv("SECRET_KEY", "fleetflow-dev-secret-key")
    SQLALCHEMY_DATABASE_URI = build_mysql_uri()
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {
        "pool_pre_ping": True,
        "pool_recycle": 280,
    }

    GENERATED_INVOICES_DIR = os.path.join(BASE_DIR, "generated", "invoices")
    GENERATED_EXPORTS_DIR = os.path.join(BASE_DIR, "generated", "exports")

    COMPANY_NAME = os.getenv("COMPANY_NAME", "FleetFlow Logistics Pvt. Ltd.")
    COMPANY_ADDRESS = os.getenv(
        "COMPANY_ADDRESS", "123 Transport Nagar, Industrial Area, India"
    )
    COMPANY_PHONE = os.getenv("COMPANY_PHONE", "+91-9876543210")
    COMPANY_EMAIL = os.getenv("COMPANY_EMAIL", "billing@fleetflow.local")


class TestingConfig(Config):
    """Testing configuration targeting a separate MySQL test database."""

    TESTING = True
    SQLALCHEMY_DATABASE_URI = build_mysql_uri(
        os.getenv("TEST_MYSQL_DATABASE", "fleetflow_test")
    )
