from flask import Blueprint, jsonify, request
from sqlalchemy.exc import IntegrityError
from app.extensions import db
from app.models.party import Party
from app.models.transport import TransportEntry
from app.utils.validators import (
    ValidationError,
    optional_str,
    require_non_empty_str,
)

parties_bp = Blueprint("parties", __name__, url_prefix="/api/parties")


@parties_bp.get("")
def list_parties():
    search = (request.args.get("search") or "").strip()
    query = Party.query
    if search:
        pattern = f"%{search}%"
        query = query.filter(
            db.or_(
                Party.party_name.ilike(pattern),
                Party.gstin.ilike(pattern),
                Party.address.ilike(pattern),
            )
        )
    parties = query.order_by(Party.party_name.asc()).all()
    include_stats = request.args.get("include_stats", "false").lower() == "true"
    return jsonify([p.to_dict(include_stats=include_stats) for p in parties]), 200


@parties_bp.post("")
def create_party():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        raise ValidationError("Request body must be valid JSON.")

    party_name = require_non_empty_str(data, "party_name", "Party name", max_len=150)
    address = optional_str(data, "address")
    gstin = optional_str(data, "gstin", max_len=20)
    if gstin:
        gstin = gstin.upper()

    party = Party(party_name=party_name, address=address, gstin=gstin)
    try:
        db.session.add(party)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return (
            jsonify({"error": "A party with this GSTIN already exists."}),
            409,
        )

    return jsonify(party.to_dict()), 201


@parties_bp.get("/<int:party_id>")
def get_party(party_id: int):
    party = db.session.get(Party, party_id)
    if not party:
        return jsonify({"error": f"Party {party_id} not found."}), 404

    payload = party.to_dict(include_stats=True)
    entries = (
        TransportEntry.query.filter_by(party_id=party_id)
        .order_by(TransportEntry.transport_date.desc(), TransportEntry.entry_id.desc())
        .all()
    )
    payload["history"] = [e.to_dict() for e in entries]
    return jsonify(payload), 200


@parties_bp.put("/<int:party_id>")
def update_party(party_id: int):
    party = db.session.get(Party, party_id)
    if not party:
        return jsonify({"error": f"Party {party_id} not found."}), 404

    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        raise ValidationError("Request body must be valid JSON.")

    party.party_name = require_non_empty_str(
        data, "party_name", "Party name", max_len=150
    )
    party.address = optional_str(data, "address")
    gstin = optional_str(data, "gstin", max_len=20)
    party.gstin = gstin.upper() if gstin else None

    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return (
            jsonify({"error": "A party with this GSTIN already exists."}),
            409,
        )

    return jsonify(party.to_dict()), 200


@parties_bp.delete("/<int:party_id>")
def delete_party(party_id: int):
    party = db.session.get(Party, party_id)
    if not party:
        return jsonify({"error": f"Party {party_id} not found."}), 404

    dependent_count = TransportEntry.query.filter_by(party_id=party_id).count()
    if dependent_count > 0:
        return (
            jsonify(
                {
                    "error": (
                        f"Cannot delete party '{party.party_name}' because it has "
                        f"{dependent_count} linked transportation record(s)."
                    )
                }
            ),
            409,
        )

    try:
        db.session.delete(party)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return (
            jsonify(
                {
                    "error": "Cannot delete party because it is referenced by existing records."
                }
            ),
            409,
        )

    return jsonify({"message": "Party deleted successfully."}), 200
