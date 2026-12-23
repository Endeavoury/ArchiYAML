import asyncio
import io
import json

import pytest
from mcp import Client

from archiyaml import load, store, validate
from archiyaml.discovery import reconcile
from archiyaml.editor import editor
from backend.api.context import create_server
from backend.api.server import app


@pytest.fixture
def database(tmp_path, monkeypatch):
    path = tmp_path / "shared.db"
    monkeypatch.setitem(app.config, "MODELS", tmp_path)
    monkeypatch.setenv("ARCHIYAML_DB", str(path))
    monkeypatch.setenv("ARCHIYAML_EDIT_TOKEN", "demo")
    store.initialize(path, load("docs/demo/orders.yaml"))
    return path


def test_compare_and_save(database):
    client = app.test_client()
    assert client.get("/api/projects").json == ["workspace.yaml"]
    assert client.get("/api/projects/workspace.yaml").json["revision"] == 1
    assert (
        client.get("/api/projects/workspace.yaml/quality").json["counts"]["views"] == 4
    )
    edits = {
        "view": "services",
        "revision": 1,
        "bounds": {
            ref: {"x": x, "y": 0, "width": 200, "height": 80}
            for ref, x in [("tracking", 0), ("fulfill", 320)]
        },
    }
    url = "/api/workspace/layout"
    assert client.post(url, json=edits).status_code == 403
    headers = {"Authorization": "Bearer demo"}
    assert client.post(url, json=edits, headers=headers).json["revision"] == 2
    assert client.post(url, json=edits, headers=headers).status_code == 409
    assert client.get("/api/workspace/revision").json["revision"] == 2
    assert store.read(database)[1]["views"][2]["nodes"][1]["bounds"]["x"] == 320
    store.save(database, 2, store.read(database, 1)[1], "undo")
    assert len(store.history(database)) == 3
    with pytest.raises(store.Conflict):
        store.save(database, 2, store.read(database, 1)[1], "stale")
    with pytest.raises(FileExistsError):
        store.initialize(database, load("docs/demo/orders.yaml"))


def test_editor(database):
    async def run():
        async with Client(editor(database)) as client:
            args = {"id": "tracking", "title": "Parcel tracking", "revision": 1}
            assert (
                await client.call_tool("apply_rename", {**args, "confirm": True})
            ).is_error
            preview = await client.call_tool("preview_rename", args)
            assert not preview.is_error, preview.content
            assert store.read(database)[0] == 1
            assert (
                await client.call_tool("apply_rename", {**args, "confirm": False})
            ).is_error
            assert not (
                await client.call_tool("apply_rename", {**args, "confirm": True})
            ).is_error
        async with Client(create_server(database.parent)) as client:
            record = await client.call_tool(
                "get_element", {"path": "workspace.yaml", "id": "tracking"}
            )
            assert record.structured_content["element"]["name"] == "Parcel tracking"

    asyncio.run(run())


def test_ask(database, monkeypatch):
    client = app.test_client()
    url = "/api/projects/workspace.yaml/chat"
    args = {"view": "services", "question": "Who uses tracking?"}
    monkeypatch.delenv("ARCHIYAML_OLLAMA_MODEL", raising=False)
    assert client.post(url, json=args).status_code == 404
    monkeypatch.setenv("ARCHIYAML_OLLAMA_MODEL", "mock")

    def reply(request, timeout):
        assert b"tracking" in request.data and b"reliable" not in request.data
        msg = json.dumps({"answer": "Fulfillment", "ids": ["fulfill", "unknown"]})
        return io.BytesIO(json.dumps({"message": {"content": msg}}).encode())

    monkeypatch.setattr("backend.api.collaboration.urlopen", reply)
    assert client.post(url, json=args).json["ids"] == ["fulfill"]


def test_discovery():
    model = load("docs/demo/orders.yaml")
    data = {
        "Reservations": [
            {"Instances": [{"InstanceId": "i-123abc", "State": {"Name": "running"}}]}
        ]
    }
    updated, changes = reconcile(model, data)
    assert changes[0]["add"] == "ec2-i-123abc"
    assert len(model["elements"]) == 5
    assert reconcile(updated, data)[1] == []
    with pytest.raises(TypeError):
        reconcile(model, {})


def test_contracts():
    from pathlib import Path

    from tools.contracts import contracts

    expected = json.loads(Path("docs/contracts.json").read_text())
    actual = asyncio.run(contracts())
    assert actual == expected
    for filename in (
        "docs/demo/orders.yaml",
        "tests/fixtures/orders.yaml",
        "tests/fixtures/enterprise.yaml",
    ):
        assert not validate(load(filename), strict=True)["errors"]
