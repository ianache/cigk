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


def test_registry_history(tmp_path):
    settings = Settings(database_url=f"sqlite:///{tmp_path / 'history.db'}", registry_token="secret")
    with TestClient(create_app(settings)) as client:
        Base.metadata.create_all(client.app.state.engine)
        h = {"Authorization": "Bearer secret"}
        p = client.post("/v1/products", json={"slug": "cgo"}, headers=h).json()
        c = client.post("/v1/components", json={"slug": "vehicle"}, headers=h).json()
        r = client.post("/v1/repositories", json={
            "provider": "gitlab", "instance": "git.example.com", "external_id": "1",
            "clone_url": "https://git.example.com/team/vehicle.git",
        }, headers=h)
        assert r.status_code == 201
        rid = r.json()["id"]
        binding = {"component_id": c["id"], "repository_id": rid, "path_prefix": "src"}
        assert client.post("/v1/repository-bindings", json=binding, headers=h).status_code == 201
        assert client.post("/v1/repository-bindings", json={**binding, "path_prefix": "../bad"},
                           headers=h).status_code == 422
        assert client.post("/v1/branch-policies", json={
            "repository_id": rid, "pattern": "main", "enabled": True, "revision": 1,
        }, headers=h).status_code == 201
        assert client.get("/v1/components", headers=h).json() == [c]
        assert client.post("/v1/dependencies", json={
            "consumer_id": c["id"], "provider_id": c["id"], "kind": "SHARED_LIBRARY",
        }, headers=h).status_code == 201
        kb = {"repository_id": rid, "scope": "product", "product_id": p["id"], "branch": "main"}
        assert client.post("/v1/knowledge-repositories", json=kb, headers=h).status_code == 201
        assert client.post("/v1/knowledge-repositories", json={**kb, "product_id": None},
                           headers=h).status_code == 422
        before = client.get("/v1/catalog-revisions", headers=h).json()
        assert len(before) == 7
        assert client.post("/v1/products", json={"slug": "cgo"}, headers=h).status_code == 409
        assert client.get("/v1/catalog-revisions", headers=h).json() == before
        assert client.get("/v1/catalog-revisions", headers=h,
                          params={"after": before[-1]["revision"]}).json() == []


def test_revision_precondition(tmp_path):
    settings = Settings(database_url=f"sqlite:///{tmp_path / 'revision.db'}", registry_token="secret")
    with TestClient(create_app(settings)) as client:
        Base.metadata.create_all(client.app.state.engine)
        h = {"Authorization": "Bearer secret", "If-Match": '"0"'}
        assert client.post("/v1/products", json={"slug": "cgo"}, headers=h).status_code == 201
        assert client.post("/v1/products", json={"slug": "sigo"}, headers=h).status_code == 412
        h["If-Match"] = '"1"'
        assert client.post("/v1/products", json={"slug": "sigo"}, headers=h).status_code == 201


def test_catalog_page_and_update(tmp_path):
    settings = Settings(database_url=f"sqlite:///{tmp_path / 'page.db'}", registry_token="secret")
    with TestClient(create_app(settings)) as client:
        Base.metadata.create_all(client.app.state.engine)
        h = {"Authorization": "Bearer secret"}
        p = client.post("/v1/products", json={"slug": "cgo"}, headers=h).json()
        client.post("/v1/products", json={"slug": "sigo"}, headers=h)
        page = client.get("/v1/catalog/products", params={"limit": 1}, headers=h)
        assert page.status_code == 200
        cursor = page.json()["next_cursor"]
        second = client.get("/v1/catalog/products", params={"cursor": cursor}, headers=h)
        assert len(second.json()["items"]) == 1
        assert second.json()["items"] != page.json()["items"]
        url = f"/v1/catalog/products/{p['id']}"
        assert client.put(url, json={"slug": "cgo2"}, headers=h).status_code == 428
        assert client.put(url, json={"slug": "cgo2"}, headers={**h, "If-Match": '"0"'}).status_code == 412
        assert client.put(url, json={"slug": "cgo2"},
                          headers={**h, "If-Match": page.headers["ETag"]}).status_code == 200
        assert client.get("/v1/catalog/products", params={"cursor": cursor}, headers=h).status_code == 400
        assert client.get("/v1/catalog/products", params={"limit": 101}, headers=h).status_code == 422
