from flask import Blueprint, jsonify
from sqlalchemy import text
from app.extensions import db
from app.services.report_service import get_dashboard_stats

dashboard_bp = Blueprint("dashboard", __name__, url_prefix="/api")


@dashboard_bp.get("/dashboard")
def dashboard_stats():
    stats = get_dashboard_stats()
    return jsonify(stats), 200


@dashboard_bp.get("/health")
def health_check():
    try:
        db.session.execute(text("SELECT 1"))
        return jsonify({"status": "ok", "database": "connected"}), 200
    except Exception as exc:
        return (
            jsonify(
                {
                    "status": "error",
                    "database": "disconnected",
                    "detail": str(exc),
                }
            ),
            503,
        )
