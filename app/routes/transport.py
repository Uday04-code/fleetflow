from flask import Blueprint, jsonify, request
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError
from app.extensions import db
from app.models.invoice import Invoice
from app.models.party import Party
from app.models.transport import TransportEntry
from app.models.vehicle import Vehicle
from app.services.report_service import apply_transport_filters
from app.utils.validators import (
    ValidationError,
    optional_str,
    parse_date,
    parse_non_negative_decimal,
    parse_positive_int,
    require_non_empty_str,
)

transport_bp = Blueprint("transport", __name__, url_prefix="/api/transport")


def _validate_transport_payload(data: dict) -> dict:
    party_id = parse_positive_int(data, "party_id", "Party")
    vehicle_id = parse_positive_int(data, "vehicle_id", "Vehicle")

    if not db.session.get(Party, party_id):
        raise ValidationError(f"Selected party (ID {party_id}) does not exist.")
    if not db.session.get(Vehicle, vehicle_id):
        raise ValidationError(f"Selected vehicle (ID {vehicle_id}) does not exist.")

    transport_date = parse_date(data, "transport_date", "Transportation date")
    dc_number = optional_str(data, "dc_number", max_len=50)
    loading = require_non_empty_str(data, "loading", "Loading location", max_len=150)
    unloading = require_non_empty_str(
        data, "unloading", "Unloading location", max_len=150
    )
    quantity = parse_non_negative_decimal(data, "quantity", "Quantity")
    rate = parse_non_negative_decimal(data, "rate", "Rate")

    return {
        "party_id": party_id,
        "vehicle_id": vehicle_id,
        "transport_date": transport_date,
        "dc_number": dc_number,
        "loading": loading,
        "unloading": unloading,
        "quantity": quantity,
        "rate": rate,
    }


@transport_bp.get("")
def list_transport_entries():
    query = (
        db.session.query(TransportEntry)
        .join(Party, TransportEntry.party_id == Party.party_id)
        .join(Vehicle, TransportEntry.vehicle_id == Vehicle.vehicle_id)
    )
    query = apply_transport_filters(query, request.args)

    amount_expr = func.coalesce(
        TransportEntry.amount, TransportEntry.quantity * TransportEntry.rate
    )
    sort_map = {
        "entry_id": TransportEntry.entry_id,
        "transport_date": TransportEntry.transport_date,
        "party_name": Party.party_name,
        "vehicle_number": Vehicle.vehicle_number,
        "quantity": TransportEntry.quantity,
        "rate": TransportEntry.rate,
        "amount": amount_expr,
    }
    sort_by = request.args.get("sort_by", "transport_date")
    sort_col = sort_map.get(sort_by, TransportEntry.transport_date)
    sort_dir = request.args.get("sort_dir", "desc").lower()

    if sort_dir == "asc":
        query = query.order_by(sort_col.asc(), TransportEntry.entry_id.asc())
    else:
        query = query.order_by(sort_col.desc(), TransportEntry.entry_id.desc())

    # Optional pagination
    page = request.args.get("page", type=int)
    per_page = request.args.get("per_page", type=int)
    if page is not None and per_page is not None:
        page = max(page, 1)
        per_page = min(max(per_page, 1), 100)
        pagination = query.paginate(page=page, per_page=per_page, error_out=False)
        return (
            jsonify(
                {
                    "items": [item.to_dict() for item in pagination.items],
                    "total": pagination.total,
                    "page": pagination.page,
                    "per_page": pagination.per_page,
                    "pages": pagination.pages,
                }
            ),
            200,
        )

    entries = query.all()
    return jsonify([e.to_dict() for e in entries]), 200


@transport_bp.post("")
def create_transport_entry():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        raise ValidationError("Request body must be valid JSON.")

    cleaned = _validate_transport_payload(data)
    entry = TransportEntry(**cleaned)

    try:
        db.session.add(entry)
        db.session.commit()
        db.session.refresh(entry)
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "Database constraint failed while saving entry."}), 400

    return jsonify(entry.to_dict()), 201


@transport_bp.get("/<int:entry_id>")
def get_transport_entry(entry_id: int):
    entry = db.session.get(TransportEntry, entry_id)
    if not entry:
        return jsonify({"error": f"Transport entry {entry_id} not found."}), 404
    return jsonify(entry.to_dict()), 200


@transport_bp.put("/<int:entry_id>")
def update_transport_entry(entry_id: int):
    entry = db.session.get(TransportEntry, entry_id)
    if not entry:
        return jsonify({"error": f"Transport entry {entry_id} not found."}), 404

    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        raise ValidationError("Request body must be valid JSON.")

    cleaned = _validate_transport_payload(data)
    for key, value in cleaned.items():
        setattr(entry, key, value)

    try:
        db.session.commit()
        db.session.refresh(entry)
        # Keep existing invoice total_amount synchronized if invoiced
        if entry.invoice:
            entry.invoice.total_amount = entry.computed_amount
            db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "Database constraint failed while updating entry."}), 400

    return jsonify(entry.to_dict()), 200


@transport_bp.delete("/<int:entry_id>")
def delete_transport_entry(entry_id: int):
    entry = db.session.get(TransportEntry, entry_id)
    if not entry:
        return jsonify({"error": f"Transport entry {entry_id} not found."}), 404

    if Invoice.query.filter_by(entry_id=entry_id).first():
        return (
            jsonify(
                {
                    "error": (
                        f"Cannot delete transport entry {entry_id} because an invoice "
                        "has already been generated for it."
                    )
                }
            ),
            409,
        )

    try:
        db.session.delete(entry)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return (
            jsonify(
                {"error": "Cannot delete transport entry due to linked records."}
            ),
            409,
        )

    return jsonify({"message": "Transport entry deleted successfully."}), 200
