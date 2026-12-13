from flask import Blueprint, render_template

pages_bp = Blueprint("pages", __name__)


@pages_bp.get("/")
def dashboard_page():
    return render_template("dashboard.html", active_page="dashboard")


@pages_bp.get("/parties")
def parties_page():
    return render_template("parties.html", active_page="parties")


@pages_bp.get("/vehicles")
def vehicles_page():
    return render_template("vehicles.html", active_page="vehicles")


@pages_bp.get("/transport/new")
def transport_new_page():
    return render_template("transport_new.html", active_page="transport_new")


@pages_bp.get("/transport")
def transport_page():
    return render_template("transport.html", active_page="transport")


@pages_bp.get("/invoices")
def invoices_page():
    return render_template("invoices.html", active_page="invoices")


@pages_bp.get("/reports")
def reports_page():
    return render_template("reports.html", active_page="reports")
