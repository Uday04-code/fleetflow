from datetime import date
from decimal import Decimal
from unittest.mock import patch
import pytest
from app.models.party import Party
from app.models.transport import TransportEntry
from app.models.vehicle import Vehicle
from app.utils.validators import ValidationError, calculate_amount


def test_automatic_amount_calculation():
    assert calculate_amount(Decimal("10"), Decimal("500")) == Decimal("5000.00")
    assert calculate_amount(Decimal("18.50"), Decimal("1200.00")) == Decimal("22200.00")


def test_negative_quantity_or_rate_rejected():
    with pytest.raises(ValidationError, match="cannot be negative"):
        calculate_amount(Decimal("-1"), Decimal("500"))
    with pytest.raises(ValidationError, match="cannot be negative"):
        calculate_amount(Decimal("10"), Decimal("-50"))


def test_create_transport_entry_rejects_negative_rate(client):
    with patch(
        "app.routes.transport.db.session.get",
        side_effect=[Party(party_id=1, party_name="A"), Vehicle(vehicle_id=1, vehicle_number="MH-01")],
    ):
        resp = client.post(
            "/api/transport",
            json={
                "party_id": 1,
                "vehicle_id": 1,
                "transport_date": "2026-03-01",
                "loading": "Pune",
                "unloading": "Mumbai",
                "quantity": 10,
                "rate": -100,
            },
        )
    assert resp.status_code == 400
    assert "cannot be negative" in resp.get_json()["error"]


def test_transport_entry_computed_amount_property():
    entry = TransportEntry(
        party_id=1,
        vehicle_id=1,
        transport_date=date(2026, 3, 1),
        loading="Pune",
        unloading="Mumbai",
        quantity=Decimal("10.00"),
        rate=Decimal("500.00"),
        amount=None,
    )
    assert entry.computed_amount == Decimal("5000.00")


@pytest.mark.mysql
def test_mysql_transport_filtering_and_generated_amount(mysql_db, client):
    p = client.post("/api/parties", json={"party_name": "Filter Party"}).get_json()
    v = client.post("/api/vehicles", json={"vehicle_number": "MH-01-AA-1111"}).get_json()

    tr = client.post(
        "/api/transport",
        json={
            "party_id": p["party_id"],
            "vehicle_id": v["vehicle_id"],
            "transport_date": "2026-03-15",
            "dc_number": "DC-TEST-01",
            "loading": "Pune",
            "unloading": "Surat",
            "quantity": 12.5,
            "rate": 800,
        },
    )
    assert tr.status_code == 201
    assert tr.get_json()["amount"] == 10000.0

    filtered = client.get(f"/api/transport?party_id={p['party_id']}&month=2026-03")
    assert filtered.status_code == 200
    assert len(filtered.get_json()) == 1

    # Party cannot be deleted while transport entry exists
    del_party = client.delete(f"/api/parties/{p['party_id']}")
    assert del_party.status_code == 409
