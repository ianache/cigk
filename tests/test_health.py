from fastapi.testclient import TestClient

from cikg.api import create_app


def test_liveness():
    response = TestClient(create_app()).get("/health/live")
    assert response.status_code == 200
    assert response.json() == {"status": "alive"}
