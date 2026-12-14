from app import app


def test_health():
    client = app.test_client()
    response = client.get("/health")

    assert response.status_code == 200
    assert response.get_json() == {"status": "ok"}


def test_index():
    client = app.test_client()
    response = client.get("/")

    data = response.get_json()

    assert response.status_code == 200
    assert data["service"] == "sentra-digital-batamv2"
    assert data["status"] == "running-v3"
    assert "build" in data
    assert "time" in data


def test_not_found():
    client = app.test_client()
    response = client.get("/halaman-tidak-ada")

    assert response.status_code == 404
