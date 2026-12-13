from unittest.mock import patch
import pytest
from app.services.report_service import apply_transport_filters
from app.utils.validators import ValidationError


def test_invalid_month_filter_raises_validation_error():
    with pytest.raises(ValidationError, match="month"):
        apply_transport_filters(None, {"month": "2026-13"})


def test_invalid_date_range_raises_validation_error():
    with pytest.raises(ValidationError, match="start_date cannot be after end_date"):
        apply_transport_filters(
            None, {"start_date": "2026-05-10", "end_date": "2026-05-01"}
        )


def test_dashboard_endpoint_returns_service_payload(client):
    sample_payload = {
        "kpis": {
            "total_parties": 6,
            "total_vehicles": 6,
            "total_loads": 16,
            "total_invoices": 7,
            "total_amount": 250000.0,
        },
        "monthly_summary": [],
        "party_summary": [],
        "recent_entries": [],
    }
    with patch("app.routes.dashboard.get_dashboard_stats", return_value=sample_payload):
        resp = client.get("/api/dashboard")
    assert resp.status_code == 200
    assert resp.get_json()["kpis"]["total_parties"] == 6


@pytest.mark.mysql
def test_mysql_reports_and_dashboard_integration(mysql_db, client):
    p = client.post("/api/parties", json={"party_name": "Report Party"}).get_json()
    v = client.post("/api/vehicles", json={"vehicle_number": "MH-03-CC-3333"}).get_json()
    client.post(
        "/api/transport",
        json={
            "party_id": p["party_id"],
            "vehicle_id": v["vehicle_id"],
            "transport_date": "2026-04-10",
            "loading": "Thane",
            "unloading": "Nashik",
            "quantity": 20,
            "rate": 600,
        },
    )

    dash = client.get("/api/dashboard")
    assert dash.status_code == 200
    assert dash.get_json()["kpis"]["total_amount"] == 12000.0

    assert len(client.get("/api/reports/party-wise").get_json()) == 1
    assert len(client.get("/api/reports/monthly").get_json()) == 1
    assert len(client.get("/api/reports/vehicle-wise").get_json()) == 1
    excel_resp = client.get("/api/reports/export-excel")
    assert excel_resp.status_code == 200


def test_export_transport_excel_creates_valid_workbook(tmp_path):
    from datetime import date
    from decimal import Decimal
    from openpyxl import load_workbook
    from app.models.party import Party
    from app.models.transport import TransportEntry
    from app.models.vehicle import Vehicle
    from app.services.export_service import export_transport_excel

    party = Party(party_id=1, party_name="Apex Steel")
    vehicle = Vehicle(vehicle_id=1, vehicle_number="MH-12-TR-4521", vehicle_type="Truck")
    entry = TransportEntry(
        entry_id=1,
        party_id=1,
        vehicle_id=1,
        transport_date=date(2026, 1, 5),
        dc_number="DC-001",
        loading="Pune",
        unloading="Mumbai",
        quantity=Decimal("10.00"),
        rate=Decimal("500.00"),
        amount=Decimal("5000.00"),
    )
    entry.party = party
    entry.vehicle = vehicle

    xlsx_path = export_transport_excel([entry], str(tmp_path))
    wb = load_workbook(xlsx_path)
    ws = wb["Transport Records"]
    assert ws.cell(row=1, column=1).value == "Entry ID"
    assert ws.cell(row=2, column=3).value == "Apex Steel"
    assert ws.cell(row=2, column=11).value == 5000.0
    assert ws.cell(row=3, column=11).value == "=SUM(K2:K2)"
