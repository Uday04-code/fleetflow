from flask import Blueprint, current_app, jsonify, request, send_file
from sqlalchemy.exc import IntegrityError
from app.extensions import db
from app.models.invoice import Invoice
from app.services.export_service import generate_invoice_pdf
from app.services.invoice_service import create_or_get_invoice
from app.utils.validators import ValidationError, parse_date, parse_positive_int

invoices_bp = Blueprint("invoices", __name__, url_prefix="/api/invoices")


@invoices_bp.get("")
def list_invoices():
    invoices = Invoice.query.order_by(
        Invoice.invoice_date.desc(), Invoice.invoice_id.desc()
    ).all()
    return jsonify([inv.to_dict() for inv in invoices]), 200


@invoices_bp.post("")
def create_invoice():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        raise ValidationError("Request body must be valid JSON.")

    entry_id = parse_positive_int(data, "entry_id", "Transport entry ID")
    invoice_date = None
    if data.get("invoice_date"):
        invoice_date = parse_date(data, "invoice_date", "Invoice date")

    try:
        invoice, created = create_or_get_invoice(entry_id, invoice_date=invoice_date)
    except IntegrityError:
        db.session.rollback()
        existing = Invoice.query.filter_by(entry_id=entry_id).first()
        if existing:
            payload = existing.to_dict()
            payload["already_exists"] = True
            return jsonify(payload), 200
        return jsonify({"error": "Failed to generate invoice due to conflict."}), 409

    payload = invoice.to_dict()
    payload["already_exists"] = not created
    return jsonify(payload), (201 if created else 200)


@invoices_bp.get("/<int:invoice_id>")
def get_invoice(invoice_id: int):
    invoice = db.session.get(Invoice, invoice_id)
    if not invoice:
        return jsonify({"error": f"Invoice {invoice_id} not found."}), 404
    return jsonify(invoice.to_dict()), 200


@invoices_bp.get("/<int:invoice_id>/pdf")
def download_invoice_pdf(invoice_id: int):
    invoice = db.session.get(Invoice, invoice_id)
    if not invoice:
        return jsonify({"error": f"Invoice {invoice_id} not found."}), 404

    company_info = {
        "name": current_app.config["COMPANY_NAME"],
        "address": current_app.config["COMPANY_ADDRESS"],
        "phone": current_app.config["COMPANY_PHONE"],
        "email": current_app.config["COMPANY_EMAIL"],
    }
    pdf_path = generate_invoice_pdf(
        invoice, current_app.config["GENERATED_INVOICES_DIR"], company_info
    )
    return send_file(
        pdf_path,
        mimetype="application/pdf",
        as_attachment=True,
        download_name=f"{invoice.invoice_number}.pdf",
    )
