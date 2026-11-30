"""HTTP tests for the local Campus Status service."""

import requests


def test_health_response(local_service_url):
    response = requests.get(f"{local_service_url}/api/health", timeout=2)
    assert response.status_code == 200
    assert response.headers["Content-Type"].startswith("application/json")
    data = response.json()
    assert data["service"] == "Campus Status"
    assert data["status"] == "healthy"
    assert data["checks"]["database"] == "ok"


def test_unavailable_response(local_service_url):
    response = requests.get(
        f"{local_service_url}/api/health/unavailable", timeout=2
    )
    assert response.status_code == 503
    assert response.json()["status"] == "unavailable"


def test_admin_requires_authentication(local_service_url):
    response = requests.get(f"{local_service_url}/api/admin", timeout=2)
    assert response.status_code == 401


def test_viewer_cannot_use_admin_endpoint(local_service_url):
    response = requests.get(
        f"{local_service_url}/api/admin",
        headers={"Authorization": "Bearer classroom-viewer"},
        timeout=2,
    )
    assert response.status_code == 403