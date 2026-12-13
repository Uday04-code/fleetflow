import os
from flask import Flask, jsonify, request
from sqlalchemy.exc import SQLAlchemyError
from app.config import Config
from app.extensions import db
from app.routes import (
    dashboard_bp,
    invoices_bp,
    pages_bp,
    parties_bp,
    reports_bp,
    transport_bp,
    vehicles_bp,
)
from app.utils.validators import ValidationError


def create_app(config_class=Config) -> Flask:
    """Application factory for FleetFlow."""
    app = Flask(__name__)
    app.config.from_object(config_class)

    os.makedirs(app.config["GENERATED_INVOICES_DIR"], exist_ok=True)
    os.makedirs(app.config["GENERATED_EXPORTS_DIR"], exist_ok=True)

    db.init_app(app)

    # Import models so SQLAlchemy metadata is aware of all tables
    from app import models  # noqa: F401

    app.register_blueprint(pages_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(parties_bp)
    app.register_blueprint(vehicles_bp)
    app.register_blueprint(transport_bp)
    app.register_blueprint(invoices_bp)
    app.register_blueprint(reports_bp)

    @app.errorhandler(ValidationError)
    def handle_validation_error(err: ValidationError):
        return jsonify({"error": err.message}), err.status_code

    @app.errorhandler(SQLAlchemyError)
    def handle_sqlalchemy_error(err: SQLAlchemyError):
        db.session.rollback()
        return (
            jsonify(
                {
                    "error": "A database error occurred. Please check database connectivity and constraints.",
                    "detail": str(err.__class__.__name__),
                }
            ),
            500,
        )

    @app.errorhandler(404)
    def handle_not_found(err):
        if request.path.startswith("/api/"):
            return jsonify({"error": "Requested API endpoint was not found."}), 404
        return "404 - Page Not Found", 404

    @app.errorhandler(405)
    def handle_method_not_allowed(err):
        if request.path.startswith("/api/"):
            return jsonify({"error": "HTTP method not allowed for this endpoint."}), 405
        return "405 - Method Not Allowed", 405

    return app
