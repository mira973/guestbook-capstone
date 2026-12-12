from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def test_root():
    response = client.get("/")
    assert response.status_code == 200
    assert "message" in response.json()


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "alive"}


def test_service_info():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["version"] == "v1.2.0"
    assert response.json()["service"] == "guestbook"
