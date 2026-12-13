def test_all_frontend_pages_render(client):
    routes = [
        ("/", "Dashboard"),
        ("/parties", "Party Management"),
        ("/vehicles", "Vehicle Management"),
        ("/transport/new", "New Transport Entry"),
        ("/transport", "Transport Records"),
        ("/invoices", "Invoice Management"),
        ("/reports", "Reports"),
    ]
    for path, expected_heading in routes:
        resp = client.get(path)
        assert resp.status_code == 200, f"{path} returned {resp.status_code}"
        html = resp.get_data(as_text=True)
        assert expected_heading in html
        assert "/static/css/style.css" in html
        assert "/static/js/app.js" in html
