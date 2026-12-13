from flask import Blueprint, current_app, jsonify, request, send_file
from app.extensions import db
from app.models.party import Party
from app.models.transport import TransportEntry
from app.models.vehicle import Vehicle
from app.services.export_service import export_transport_excel
from app.services.report_service import (
    apply_transport_filters,
    get_monthly_report,
    get_party_wise_report,
    get_vehicle_wise_report,
)

reports_bp = Blueprint("reports", __name__, url_prefix="/api/reports")


@reports_bp.get("/party-wise")
def party_wise_report():
    rows = get_party_wise_report(request.args)
    return jsonify(rows), 200


@reports_bp.get("/monthly")
def monthly_report():
    rows = get_monthly_report(request.args)
    return jsonify(rows), 200


@reports_bp.get("/vehicle-wise")
def vehicle_wise_report():
    rows = get_vehicle_wise_report(request.args)
    return jsonify(rows), 200


@reports_bp.get("/export-excel")
def export_excel_report():
    query = (
        db.session.query(TransportEntry)
        .join(Party, TransportEntry.party_id == Party.party_id)
        .join(Vehicle, TransportEntry.vehicle_id == Vehicle.vehicle_id)
    )
    query = apply_transport_filters(query, request.args)
    entries = query.order_by(
        TransportEntry.transport_date.desc(), TransportEntry.entry_id.desc()
    ).all()

    xlsx_path = export_transport_excel(
        entries, current_app.config["GENERATED_EXPORTS_DIR"]
    )
    return send_file(
        xlsx_path,
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        as_attachment=True,
        download_name="fleetflow_transport_report.xlsx",
    )
