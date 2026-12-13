from unittest.mock import MagicMock, patch
import pytest
from app.models.party import Party
from app.utils.validators import ValidationError, require_non_empty_str


def test_party_validation_requires_name():
    with pytest.raises(ValidationError, match="Party name is required"):
        require_non_empty_str({"party_name": "   "}, "party_name", "Party name")


def test_create_party_rejects_missing_name(client):
    resp = client.post("/api/parties", json={"address": "Pune"})
    assert resp.status_code == 400
    assert "Party name is required" in resp.get_json()["error"]


def test_create_party_success_mocked(client):
    with (
        patch("app.routes.parties.db.session.add") as mock_add,
        patch("app.routes.parties.db.session.commit") as mock_commit,
    ):
        resp = client.post(
            "/api/parties",
            json={
                "party_name": "Apex Steel",
                "address": "MIDC Pune",
                "gstin": "27aabca1234f1z5",
            },
        )
    assert resp.status_code == 201
    data = resp.get_json()
    assert data["party_name"] == "Apex Steel"
    assert data["gstin"] == "27AABCA1234F1Z5"
    mock_add.assert_called_once()
    mock_commit.assert_called_once()


def test_delete_party_blocked_when_dependent_entries_exist(app, client):
    fake_party = Party(party_id=1, party_name="Apex Steel")
    mock_query = MagicMock()
    mock_query.filter_by.return_value.count.return_value = 3

    with app.app_context():
        with (
            patch("app.routes.parties.db.session.get", return_value=fake_party),
            patch("app.routes.parties.TransportEntry.query", mock_query),
        ):
            resp = client.delete("/api/parties/1")

    assert resp.status_code == 409
    assert "3 linked transportation record(s)" in resp.get_json()["error"]


@pytest.mark.mysql
def test_mysql_party_crud_integration(mysql_db, client):
    create_resp = client.post(
        "/api/parties",
        json={"party_name": "Integration Steel", "address": "Pune", "gstin": "27INTGR1234F1Z5"},
    )
    assert create_resp.status_code == 201
    party_id = create_resp.get_json()["party_id"]

    list_resp = client.get("/api/parties?search=Integration")
    assert list_resp.status_code == 200
    assert len(list_resp.get_json()) == 1

    upd_resp = client.put(
        f"/api/parties/{party_id}",
        json={"party_name": "Integration Steel Updated", "address": "Mumbai", "gstin": "27INTGR1234F1Z5"},
    )
    assert upd_resp.status_code == 200
    assert upd_resp.get_json()["party_name"] == "Integration Steel Updated"

    del_resp = client.delete(f"/api/parties/{party_id}")
    assert del_resp.status_code == 200
