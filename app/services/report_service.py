from datetime import datetime
from sqlalchemy import extract, func, or_
from app.extensions import db
from app.models.invoice import Invoice
from app.models.party import Party
from app.models.transport import TransportEntry
from app.models.vehicle import Vehicle
from app.utils.validators import ValidationError


def _parse_filter_date(raw_value: str | None, label: str):
    if not raw_value:
        return None
    try:
        return datetime.strptime(raw_value.strip(), "%Y-%m-%d").date()
    except ValueError:
        raise ValidationError(f"{label} must be in YYYY-MM-DD format.")


def apply_transport_filters(query, params: dict):
    """Apply party, vehicle, month/year, date-range, and search filters to a TransportEntry query."""
    party_id = params.get("party_id")
    if party_id:
        try:
            query = query.filter(TransportEntry.party_id == int(party_id))
        except ValueError:
            raise ValidationError("party_id filter must be an integer.")

    vehicle_id = params.get("vehicle_id")
    if vehicle_id:
        try:
            query = query.filter(TransportEntry.vehicle_id == int(vehicle_id))
        except ValueError:
            raise ValidationError("vehicle_id filter must be an integer.")

    month = params.get("month")
    year = params.get("year")
    if month:
        # Supports 'YYYY-MM' or integer month '1'..'12'
        month_str = str(month).strip()
        if "-" in month_str:
            parts = month_str.split("-", 1)
            try:
                yr, mo = int(parts[0]), int(parts[1])
            except ValueError:
                raise ValidationError("month filter must be YYYY-MM or 1-12.")
            if not (1 <= mo <= 12):
                raise ValidationError("month must be between 1 and 12.")
            query = query.filter(
                extract("year", TransportEntry.transport_date) == yr,
                extract("month", TransportEntry.transport_date) == mo,
            )
        else:
            try:
                mo = int(month_str)
            except ValueError:
                raise ValidationError("month filter must be an integer (1-12) or YYYY-MM.")
            if not (1 <= mo <= 12):
                raise ValidationError("month must be between 1 and 12.")
            query = query.filter(extract("month", TransportEntry.transport_date) == mo)

    if year:
        try:
            yr = int(year)
        except ValueError:
            raise ValidationError("year filter must be a valid integer.")
        query = query.filter(extract("year", TransportEntry.transport_date) == yr)

    start_date = _parse_filter_date(params.get("start_date"), "start_date")
    end_date = _parse_filter_date(params.get("end_date"), "end_date")
    if start_date and end_date and start_date > end_date:
        raise ValidationError("start_date cannot be after end_date.")
    if start_date:
        query = query.filter(TransportEntry.transport_date >= start_date)
    if end_date:
        query = query.filter(TransportEntry.transport_date <= end_date)

    search = (params.get("search") or "").strip()
    if search:
        pattern = f"%{search}%"
        query = query.filter(
            or_(
                Party.party_name.ilike(pattern),
                Vehicle.vehicle_number.ilike(pattern),
                TransportEntry.dc_number.ilike(pattern),
                TransportEntry.loading.ilike(pattern),
                TransportEntry.unloading.ilike(pattern),
            )
        )

    return query


def get_party_wise_report(params: dict | None = None) -> list[dict]:
    """Aggregate transportation loads, quantity, and total amount per party."""
    params = params or {}
    amount_expr = func.coalesce(
        TransportEntry.amount, TransportEntry.quantity * TransportEntry.rate
    )

    subq = (
        db.session.query(TransportEntry)
        .join(Party, TransportEntry.party_id == Party.party_id)
        .join(Vehicle, TransportEntry.vehicle_id == Vehicle.vehicle_id)
    )
    subq = apply_transport_filters(subq, params).subquery()

    rows = (
        db.session.query(
            Party.party_id,
            Party.party_name,
            Party.gstin,
            func.count(subq.c.entry_id).label("total_loads"),
            func.coalesce(func.sum(subq.c.quantity), 0).label("total_quantity"),
            func.coalesce(
                func.sum(
                    func.coalesce(subq.c.amount, subq.c.quantity * subq.c.rate)
                ),
                0,
            ).label("total_amount"),
        )
        .outerjoin(subq, Party.party_id == subq.c.party_id)
        .group_by(Party.party_id, Party.party_name, Party.gstin)
        .order_by(func.coalesce(func.sum(subq.c.amount), 0).desc(), Party.party_name.asc())
        .all()
    )

    # If filtering by party_id or dates, exclude zero-load rows unless no filter was given
    has_filter = any(
        params.get(k) for k in ("party_id", "vehicle_id", "month", "year", "start_date", "end_date", "search")
    )
    results = []
    for r in rows:
        if has_filter and int(r.total_loads) == 0:
            continue
        results.append(
            {
                "party_id": r.party_id,
                "party_name": r.party_name,
                "gstin": r.gstin or "",
                "total_loads": int(r.total_loads),
                "total_quantity": float(r.total_quantity),
                "total_amount": float(r.total_amount),
            }
        )
    return results


def get_monthly_report(params: dict | None = None) -> list[dict]:
    """Aggregate transportation loads, quantity, and amount grouped by year and month."""
    params = params or {}
    amount_expr = func.coalesce(
        TransportEntry.amount, TransportEntry.quantity * TransportEntry.rate
    )
    yr_expr = extract("year", TransportEntry.transport_date)
    mo_expr = extract("month", TransportEntry.transport_date)

    query = (
        db.session.query(
            yr_expr.label("yr"),
            mo_expr.label("mo"),
            func.count(TransportEntry.entry_id).label("total_loads"),
            func.coalesce(func.sum(TransportEntry.quantity), 0).label("total_quantity"),
            func.coalesce(func.sum(amount_expr), 0).label("total_amount"),
        )
        .join(Party, TransportEntry.party_id == Party.party_id)
        .join(Vehicle, TransportEntry.vehicle_id == Vehicle.vehicle_id)
    )
    query = apply_transport_filters(query, params)
    rows = query.group_by(yr_expr, mo_expr).order_by(yr_expr.asc(), mo_expr.asc()).all()

    return [
        {
            "year": int(r.yr),
            "month": int(r.mo),
            "month_label": f"{int(r.yr):04d}-{int(r.mo):02d}",
            "total_loads": int(r.total_loads),
            "total_quantity": float(r.total_quantity),
            "total_amount": float(r.total_amount),
        }
        for r in rows
    ]


def get_vehicle_wise_report(params: dict | None = None) -> list[dict]:
    """Aggregate transportation trips, quantity, and revenue per vehicle."""
    params = params or {}

    subq = (
        db.session.query(TransportEntry)
        .join(Party, TransportEntry.party_id == Party.party_id)
        .join(Vehicle, TransportEntry.vehicle_id == Vehicle.vehicle_id)
    )
    subq = apply_transport_filters(subq, params).subquery()

    rows = (
        db.session.query(
            Vehicle.vehicle_id,
            Vehicle.vehicle_number,
            Vehicle.vehicle_type,
            func.count(subq.c.entry_id).label("total_trips"),
            func.coalesce(func.sum(subq.c.quantity), 0).label("total_quantity"),
            func.coalesce(
                func.sum(
                    func.coalesce(subq.c.amount, subq.c.quantity * subq.c.rate)
                ),
                0,
            ).label("total_amount"),
        )
        .outerjoin(subq, Vehicle.vehicle_id == subq.c.vehicle_id)
        .group_by(Vehicle.vehicle_id, Vehicle.vehicle_number, Vehicle.vehicle_type)
        .order_by(func.coalesce(func.sum(subq.c.amount), 0).desc(), Vehicle.vehicle_number.asc())
        .all()
    )

    has_filter = any(
        params.get(k) for k in ("party_id", "vehicle_id", "month", "year", "start_date", "end_date", "search")
    )
    results = []
    for r in rows:
        if has_filter and int(r.total_trips) == 0:
            continue
        results.append(
            {
                "vehicle_id": r.vehicle_id,
                "vehicle_number": r.vehicle_number,
                "vehicle_type": r.vehicle_type or "",
                "total_trips": int(r.total_trips),
                "total_quantity": float(r.total_quantity),
                "total_amount": float(r.total_amount),
            }
        )
    return results


def get_dashboard_stats() -> dict:
    """Compute live dashboard KPIs, monthly trends, party breakdown, and recent entries."""
    total_parties = db.session.query(func.count(Party.party_id)).scalar() or 0
    total_vehicles = db.session.query(func.count(Vehicle.vehicle_id)).scalar() or 0
    total_loads = db.session.query(func.count(TransportEntry.entry_id)).scalar() or 0
    total_invoices = db.session.query(func.count(Invoice.invoice_id)).scalar() or 0

    amount_expr = func.coalesce(
        TransportEntry.amount, TransportEntry.quantity * TransportEntry.rate
    )
    total_amount = (
        db.session.query(func.coalesce(func.sum(amount_expr), 0)).scalar() or 0
    )

    recent_entries = (
        TransportEntry.query.order_by(
            TransportEntry.transport_date.desc(), TransportEntry.entry_id.desc()
        )
        .limit(6)
        .all()
    )

    monthly_summary = get_monthly_report()
    party_summary = get_party_wise_report()[:6]

    return {
        "kpis": {
            "total_parties": int(total_parties),
            "total_vehicles": int(total_vehicles),
            "total_loads": int(total_loads),
            "total_invoices": int(total_invoices),
            "total_amount": float(total_amount),
        },
        "monthly_summary": monthly_summary,
        "party_summary": party_summary,
        "recent_entries": [entry.to_dict() for entry in recent_entries],
    }
