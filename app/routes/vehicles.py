from flask import Blueprint, jsonify, request
from sqlalchemy.exc import IntegrityError
from app.extensions import db
from app.models.transport import TransportEntry
from app.models.vehicle import Vehicle
from app.utils.validators import (
    ValidationError,
    optional_str,
    require_non_empty_str,
)

vehicles_bp = Blueprint("vehicles", __name__, url_prefix="/api/vehicles")


@vehicles_bp.get("")
def list_vehicles():
    search = (request.args.get("search") or "").strip()
    query = Vehicle.query
    if search:
        pattern = f"%{search}%"
        query = query.filter(
            db.or_(
                Vehicle.vehicle_number.ilike(pattern),
                Vehicle.vehicle_type.ilike(pattern),
            )
        )
    vehicles = query.order_by(Vehicle.vehicle_number.asc()).all()
    include_stats = request.args.get("include_stats", "false").lower() == "true"
    return jsonify([v.to_dict(include_stats=include_stats) for v in vehicles]), 200


@vehicles_bp.post("")
def create_vehicle():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        raise ValidationError("Request body must be valid JSON.")

    vehicle_number = require_non_empty_str(
        data, "vehicle_number", "Vehicle number", max_len=20
    ).upper()
    vehicle_type = optional_str(data, "vehicle_type", max_len=50)

    vehicle = Vehicle(vehicle_number=vehicle_number, vehicle_type=vehicle_type)
    try:
        db.session.add(vehicle)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return (
            jsonify({"error": "A vehicle with this number already exists."}),
            409,
        )

    return jsonify(vehicle.to_dict()), 201


@vehicles_bp.get("/<int:vehicle_id>")
def get_vehicle(vehicle_id: int):
    vehicle = db.session.get(Vehicle, vehicle_id)
    if not vehicle:
        return jsonify({"error": f"Vehicle {vehicle_id} not found."}), 404
    return jsonify(vehicle.to_dict(include_stats=True)), 200


@vehicles_bp.put("/<int:vehicle_id>")
def update_vehicle(vehicle_id: int):
    vehicle = db.session.get(Vehicle, vehicle_id)
    if not vehicle:
        return jsonify({"error": f"Vehicle {vehicle_id} not found."}), 404

    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        raise ValidationError("Request body must be valid JSON.")

    vehicle.vehicle_number = require_non_empty_str(
        data, "vehicle_number", "Vehicle number", max_len=20
    ).upper()
    vehicle.vehicle_type = optional_str(data, "vehicle_type", max_len=50)

    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return (
            jsonify({"error": "A vehicle with this number already exists."}),
            409,
        )

    return jsonify(vehicle.to_dict()), 200


@vehicles_bp.delete("/<int:vehicle_id>")
def delete_vehicle(vehicle_id: int):
    vehicle = db.session.get(Vehicle, vehicle_id)
    if not vehicle:
        return jsonify({"error": f"Vehicle {vehicle_id} not found."}), 404

    dependent_count = TransportEntry.query.filter_by(vehicle_id=vehicle_id).count()
    if dependent_count > 0:
        return (
            jsonify(
                {
                    "error": (
                        f"Cannot delete vehicle '{vehicle.vehicle_number}' because it is "
                        f"referenced by {dependent_count} transportation record(s)."
                    )
                }
            ),
            409,
        )

    try:
        db.session.delete(vehicle)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return (
            jsonify(
                {
                    "error": "Cannot delete vehicle because it is referenced by existing records."
                }
            ),
            409,
        )

    return jsonify({"message": "Vehicle deleted successfully."}), 200
