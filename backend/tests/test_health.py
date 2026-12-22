from fastapi.testclient import TestClient

from app.main import API_VERSION, app


def test_health_reports_ok_and_version() -> None:
    response = TestClient(app).get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "version": API_VERSION}


def test_api_docs_are_served_under_api() -> None:
    assert TestClient(app).get("/api/docs").status_code == 200
