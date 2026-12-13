from unittest.mock import MagicMock, patch
import pytest
from app.models.vehicle import Vehicle


def test_create_vehicle_rejects_missing_number(client):
    resp = client.post("/api/vehicles", json={"vehicle_type": "Truck"})
    assert resp.status_code == 400
    assert "Vehicle number is required" in resp.get_json()["error"]


def test_create_vehicle_uppercases_number(client):
    with (
        patch("app.routes.vehicles.db.session.add"),
        patch("app.routes.vehicles.db.session.commit"),
    ):
        resp = client.post(
            "/api/vehicles",
            json={"vehicle_number": "mh-12-tr-4521", "vehicle_type": "12-Wheeler"},
        )
    assert resp.status_code == 201
    assert resp.get_json()["vehicle_number"] == "MH-12-TR-4521"


def test_delete_vehicle_blocked_when_referenced(app, client):
    fake_vehicle = Vehicle(vehicle_id=2, vehicle_number="MH-12-TR-4521")
    mock_query = MagicMock()
    mock_query.filter_by.return_value.count.return_value = 2

    with app.app_context():
        with (
            patch("app.routes.vehicles.db.session.get", return_value=fake_vehicle),
            patch("app.routes.vehicles.TransportEntry.query", mock_query),
        ):
            resp = client.delete("/api/vehicles/2")

    assert resp.status_code == 409
    assert "referenced by 2 transportation record(s)" in resp.get_json()["error"]


@pytest.mark.mysql
def test_mysql_vehicle_crud_integration(mysql_db, client):
    create_resp = client.post(
        "/api/vehicles",
        json={"vehicle_number": "mh-12-zz-9999", "vehicle_type": "Trailer"},
    )
    assert create_resp.status_code == 201
    assert create_resp.get_json()["vehicle_number"] == "MH-12-ZZ-9999"
    vehicle_id = create_resp.get_json()["vehicle_id"]

    list_resp = client.get("/api/vehicles?search=ZZ-9999")
    assert list_resp.status_code == 200
    assert len(list_resp.get_json()) == 1

    del_resp = client.delete(f"/api/vehicles/{vehicle_id}")
    assert del_resp.status_code == 200
