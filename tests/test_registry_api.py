from fastapi.testclient import TestClient

from cikg.api import create_app
from cikg.config import Settings
from cikg.db import Base


def test_registry_api(tmp_path):
    settings = Settings(database_url=f"sqlite:///{tmp_path / 'api.db'}", registry_token="test-secret")
    with TestClient(create_app(settings)) as client:
        Base.metadata.create_all(client.app.state.engine)
        assert client.get("/v1/products").status_code == 401
        headers = {"Authorization": "Bearer test-secret"}
        p = client.post("/v1/products", json={"slug": "cgo"}, headers=headers)
        assert p.status_code == 201
        assert client.post("/v1/products", json={"slug": "cgo"}, headers=headers).status_code == 409
        c = client.post("/v1/components", json={"slug": "vehicle-service"}, headers=headers)
        assert c.status_code == 201
        binding = {"product_id": p.json()["id"], "component_id": c.json()["id"]}
        assert client.post("/v1/bindings", json=binding, headers=headers).status_code == 201
        assert client.get("/v1/products", headers=headers).json() == [p.json()]
