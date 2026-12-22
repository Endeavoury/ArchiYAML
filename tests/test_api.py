from pathlib import Path

import pytest

from backend.api.server import app


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setitem(app.config, "MODELS", Path("tests/fixtures"))
    return app.test_client()


def test_models(client):
    names = client.get("/api/projects").json
    assert "orders.yaml" in names
    for name in names:
        response = client.get("/api/model", query_string={"name": name})
        assert response.status_code == 200
        assert response.headers["Cache-Control"] == "no-store"
        assert not response.json["warnings"]
        assert response.json["kinds"]["ApplicationService"]["layer"] == "application"


def test_import(client):
    files = {
        str(p.relative_to("tests/fixtures")): p.read_text()
        for p in (Path("tests/fixtures") / "orders-elements").glob("*.yaml")
    }
    files["orders.yaml"] = Path("tests/fixtures/orders.yaml").read_text()
    response = client.post("/api/open", json={"name": "orders.yaml", "files": files})
    assert response.json == client.get("/api/model?name=orders.yaml").json
    files.pop("orders-elements/fulfill.yaml")
    broken = client.post("/api/open", json={"name": "orders.yaml", "files": files})
    assert broken.status_code == 422
    assert "fulfill.yaml" in broken.json["error"]


def test_isolation(client, tmp_path, monkeypatch):
    (tmp_path / "link.yaml").symlink_to(Path("tests/fixtures/orders.yaml").resolve())
    monkeypatch.setitem(app.config, "MODELS", tmp_path)
    assert client.get("/api/projects").json == []
    for name in ["../base.yaml", "/etc/passwd", "link.yaml"]:
        assert client.get("/api/model", query_string={"name": name}).status_code == 404
    for name in ["../escape.yaml", "/tmp/test.yaml", "sub/dir/file.yaml", "file.txt"]:
        assert (
            client.post(
                "/api/open", json={"name": name, "files": {name: "x"}}
            ).status_code
            == 400
        )


def test_upload_errors_and_warnings(client):
    def upload(contents):
        return client.post(
            "/api/open", json={"name": "m.yaml", "files": {"m.yaml": contents}}
        )

    assert upload("a: 1\na: 2").status_code == 422
    result = upload(
        Path("tests/fixtures/orders.json").read_text().replace("Serving", "Realization")
    )
    assert "unchecked" in result.json["warnings"][0]


def test_api_is_json_only(client):
    assert "GET /api/projects/<name>" in client.get("/api").json["endpoints"]
    assert client.get("/api/health").json == {"status": "ok"}
    assert client.get("/assets/app.js").status_code == 404
    assert client.get("/api/kinds/Serving").json["sourceRole"] == "provider"
    assert client.get("/api/types").json["version"] == "3.2"
    assert client.get("/api/kinds/Unknown").status_code == 404


def test_project_queries(client):
    base = "/api/projects/orders.yaml"
    model = client.get(base).json
    assert model == client.get("/api/model?name=orders.yaml").json

    def read(path):
        result = client.get(base + path)
        assert result.status_code == 200 and result.json["warnings"] == []
        return result.json["data"]

    assert read("/views") == [{"id": "overview", "name": "Business support"}]
    assert read("/views/overview")["view"]["id"] == "overview"
    assert read("/elements") == model["data"]["elements"]
    assert read("/elements?kind=ApplicationService") == [read("/elements/tracking")]
    assert read("/neighbors/tracking") == [
        {"ref": "fulfill", "relationship": "supports"}
    ]
    assert read("/relationships") == [read("/relationships/supports")]
    assert read("/relationships?kind=Triggering") == []
    for path in ["views", "neighbors", "elements", "relationships"]:
        result = client.get(f"{base}/{path}/missing")
        assert result.status_code == 404 and "missing" in result.json["error"]


def test_api_errors(client):
    for result, status in [
        (client.get("/api/projects/missing.yaml"), 404),
        (client.post("/api/projects"), 405),
        (client.post("/api/open", data="bad", content_type="application/json"), 400),
        (client.post("/api/open", data="bad"), 415),
    ]:
        assert result.status_code == status
        assert result.is_json and result.json["error"]


def test_upload_stays_in_memory(client, monkeypatch):
    def unexpected_write(*args, **kwargs):
        pytest.fail("uploads must not create files or directories")

    monkeypatch.setattr(Path, "mkdir", unexpected_write)
    monkeypatch.setattr(Path, "write_text", unexpected_write)
    files = {"orders.yaml": Path("tests/fixtures/orders.yaml").read_text()}
    response = client.post("/api/open", json={"name": "orders.yaml", "files": files})
    # Missing elements must never fall back to the mounted workspace.
    assert response.status_code == 422
    assert "missing uploaded file" in response.json["error"]
    for key in ["../bad.yaml", "dir\\bad.yaml", "./bad.yaml", "dir/../bad.yaml"]:
        response = client.post(
            "/api/open", json={"name": "orders.yaml", "files": {**files, key: ""}}
        )
        assert response.status_code == 400
