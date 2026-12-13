from datetime import date
from decimal import Decimal
from unittest.mock import MagicMock, patch
import pytest
from app.models.invoice import Invoice
from app.models.transport import TransportEntry


def test_duplicate_invoice_prevention_returns_existing(app, client):
    fake_entry = TransportEntry(
        entry_id=5,
        party_id=1,
        vehicle_id=1,
        transport_date=date(2026, 2, 1),
        loading="Pune",
        unloading="Mumbai",
        quantity=Decimal("10.00"),
        rate=Decimal("500.00"),
        amount=Decimal("5000.00"),
    )
    existing_invoice = Invoice(
        invoice_id=12,
        entry_id=5,
        invoice_number="INV-2026-0005",
        invoice_date=date(2026, 2, 2),
        total_amount=Decimal("5000.00"),
    )
    existing_invoice.transport_entry = fake_entry

    mock_inv_query = MagicMock()
    mock_inv_query.filter_by.return_value.first.return_value = existing_invoice

    with app.app_context():
        with (
            patch("app.services.invoice_service.db.session.get", return_value=fake_entry),
            patch("app.services.invoice_service.Invoice.query", mock_inv_query),
        ):
            resp = client.post("/api/invoices", json={"entry_id": 5})

    assert resp.status_code == 200
    data = resp.get_json()
    assert data["invoice_number"] == "INV-2026-0005"
    assert data["already_exists"] is True


def test_create_invoice_missing_entry_returns_404(client):
    with patch("app.services.invoice_service.db.session.get", return_value=None):
        resp = client.post("/api/invoices", json={"entry_id": 9999})
    assert resp.status_code == 404
    assert "not found" in resp.get_json()["error"]


@pytest.mark.mysql
def test_mysql_invoice_generation_integration(mysql_db, client):
    p = client.post("/api/parties", json={"party_name": "Invoice Party"}).get_json()
    v = client.post("/api/vehicles", json={"vehicle_number": "MH-02-BB-2222"}).get_json()
    tr = client.post(
        "/api/transport",
        json={
            "party_id": p["party_id"],
            "vehicle_id": v["vehicle_id"],
            "transport_date": "2026-04-01",
            "loading": "Nagpur",
            "unloading": "Pune",
            "quantity": 10,
            "rate": 500,
        },
    ).get_json()

    inv1 = client.post("/api/invoices", json={"entry_id": tr["entry_id"]})
    assert inv1.status_code == 201
    assert inv1.get_json()["total_amount"] == 5000.0
    assert inv1.get_json()["already_exists"] is False

    # Second attempt must return existing invoice without creating duplicate
    inv2 = client.post("/api/invoices", json={"entry_id": tr["entry_id"]})
    assert inv2.status_code == 200
    assert inv2.get_json()["already_exists"] is True
    assert inv2.get_json()["invoice_id"] == inv1.get_json()["invoice_id"]


def test_generate_invoice_pdf_creates_valid_pdf(tmp_path):
    from app.models.party import Party
    from app.models.vehicle import Vehicle
    from app.services.export_service import generate_invoice_pdf

    party = Party(
        party_id=1,
        party_name="Apex Steel & Alloys Pvt. Ltd.",
        address="Plot 45, MIDC Pune",
        gstin="27AABCA1234F1Z5",
    )
    vehicle = Vehicle(
        vehicle_id=1, vehicle_number="MH-12-TR-4521", vehicle_type="12-Wheeler Truck"
    )
    entry = TransportEntry(
        entry_id=1,
        party_id=1,
        vehicle_id=1,
        transport_date=date(2026, 1, 5),
        dc_number="DC-2026-001",
        loading="Pune MIDC",
        unloading="Mumbai Port",
        quantity=Decimal("18.50"),
        rate=Decimal("1200.00"),
        amount=Decimal("22200.00"),
    )
    entry.party = party
    entry.vehicle = vehicle

    invoice = Invoice(
        invoice_id=1,
        entry_id=1,
        invoice_number="INV-2026-0001",
        invoice_date=date(2026, 1, 6),
        total_amount=Decimal("22200.00"),
    )
    invoice.transport_entry = entry

    pdf_path = generate_invoice_pdf(
        invoice,
        str(tmp_path),
        {
            "name": "FleetFlow Logistics Pvt. Ltd.",
            "address": "123 Transport Nagar",
            "phone": "+91-9876543210",
            "email": "billing@fleetflow.local",
        },
    )
    with open(pdf_path, "rb") as fh:
        header = fh.read(5)
    assert header == b"%PDF-"


def test_invoice_pdf_endpoint_returns_pdf(client, tmp_path):
    fake_entry = TransportEntry(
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
    fake_invoice = Invoice(
        invoice_id=1,
        entry_id=1,
        invoice_number="INV-2026-0001",
        invoice_date=date(2026, 1, 6),
        total_amount=Decimal("5000.00"),
    )
    fake_invoice.transport_entry = fake_entry

    with patch("app.routes.invoices.db.session.get", return_value=fake_invoice):
        resp = client.get("/api/invoices/1/pdf")

    assert resp.status_code == 200
    assert resp.mimetype == "application/pdf"
    assert resp.data.startswith(b"%PDF-")
