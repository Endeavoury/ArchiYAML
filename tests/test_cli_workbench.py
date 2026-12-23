"""End-to-end model workflows using the CLI and real YAML files."""

import json
import subprocess
import threading
from http.server import ThreadingHTTPServer
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import urlopen

import pytest

from archiyaml.cli import main
from archiyaml.preview import handler


@pytest.fixture
def run(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("XDG_STATE_HOME", str(tmp_path / "state"))
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "config"))
    monkeypatch.chdir(tmp_path)
    assert main(["scaffold", "service", "demo"]) == 0
    monkeypatch.chdir("demo")
    capsys.readouterr()

    def invoke(*args, code=0):
        status = main(list(args))
        out = capsys.readouterr()
        assert status == code, (args, out.err)
        return out.out if not code else out.err

    return invoke


def test_inspection(run):
    assert "tracking" in run("ls", "obj", "--kind", "ApplicationService")
    assert "fulfill" not in run("list", "object", "--group", "application")
    assert "supports" in run("ls", "rel", "--source", "tracking", "--target", "fulfill")
    assert "tracking" in run("search", "TRACKING", "-o", "csv")
    assert "ApplicationService" in run("get", "obj", "tracking", "-o", "tree")
    assert "services" in run("describe", "object", "tracking")
    assert "fulfill" in run("neighbors", "tracking")
    assert "tracking" in run("dependencies", "fulfill")
    assert "Serving" in run("tree", "tracking")
    assert (
        json.loads(run("path", "tracking", "fulfill", "--json"))["items"][0]["id"]
        == "fulfill"
    )
    assert "No matching" in run(
        "path", "fulfill", "tracking", "--direction", "downstream", code=1
    )
    assert "missingOwner" in run("doctor")
    run("lint", code=1)
    assert json.loads(run("stats", "--json"))["viewCoveragePercent"] == 100


def test_rename_clone_metadata_and_views(run):
    run("rename", "obj", "tracking", "alerts")
    run("rename", "rel", "supports", "enables")
    assert not Path("elements/tracking.yaml").exists()
    assert "alerts" in run("view", "services", "preview")
    assert "enables" in run("view", "services", "--json")
    run("clone", "object", "alerts", "backup")
    assert "backup" in run("duplicates") and "backup" in run("orphans")
    assert "backup" in run("ls", "obj", "--unused")
    run("set", "backup", "owner", "Ops")
    run("set", "backup", "properties.sla", "99.9", "--json-value")
    run("tag", "backup", "critical")
    run("label", "backup", "domain=sales")
    row = json.loads(run("get", "object", "backup", "-o", "json"))
    assert row["properties"]["sla"] == 99.9
    assert row["metadata"] == {
        "owner": "Ops",
        "tags": ["critical"],
        "labels": {"domain": "sales"},
    }
    run("unset", "backup", "properties.sla")
    assert "backup" in run("ls", "obj", "--owner", "Ops")
    run("move", "object", "backup", "--group", "business", code=1)
    run("move", "object", "backup", "--group", "business", "--kind", "BusinessService")
    assert "BusinessService" in run("get", "obj", "backup")
    run("add", "view", "flow", "--objects", "alerts", "fulfill")
    run("view", "flow", "layout", "--direction", "LR")
    assert "LR" in run("view", "flow", "preview")
    run("view", "flow", "remove", "relation", "enables")
    run("view", "flow", "add", "rel", "enables")
    run("view", "flow", "add", "obj", "backup")
    run("edit", "view", "flow", "--title", "Order flow")
    assert "Order flow" in run("list", "view")
    run("rm", "view", "flow")
    run("validate", "--strict")
    run("clone", "obj", "backup", "../oops", code=1)
    run("rename", "obj", "backup", "alerts", code=1)


def test_history_and_conflicts(run):
    original = Path("architecture.yaml").read_bytes()
    run("snapshot", "create", "base")
    assert "base" in run("snapshot", "list")
    run("rename", "object", "tracking", "orders")
    assert "orders" in run("diff")
    assert "orders.yaml" in run("history")
    run("undo")
    assert Path("architecture.yaml").read_bytes() == original
    assert Path("elements/tracking.yaml").is_file()
    run("redo")
    run("snapshot", "restore", "base")
    assert Path("architecture.yaml").read_bytes() == original
    assert not Path("elements/orders.yaml").exists()
    run("edit", "object", "tracking", "--title", "Changed")
    path = Path("elements/tracking.yaml")
    path.write_text(path.read_text() + "# external change\n")
    assert "outside" in run("undo", code=1)
    assert "# external" in path.read_text()


def test_inline_rename_and_fix(run):
    data = json.loads(run("export"))
    data["views"][0]["nodes"].append(data["views"][0]["nodes"][0])
    path = Path("inline.yaml")
    path.write_text(json.dumps(data))
    run("validate", str(path), code=1)
    run("validate", str(path), "--fix")
    run("rename", "obj", "tracking", "service", "--file", str(path))
    run("validate", str(path), "--strict")
    assert "service" in run("ls", "object", str(path))


def test_context_and_completion(run):
    def shell(*argv):
        return subprocess.check_output(["archiyaml", *argv], text=True)

    shell("context", "add", "demo", "architecture.yaml")
    shell("context", "use", "demo")
    shell("config", "set", "default-file", "other.yaml")
    assert "tracking" in shell("ls", "obj")
    shell("context", "clear")
    assert "other.yaml" in shell("config", "get", "default-file")
    assert "archiyaml" in shell("completion", "bash")
    shell("config", "set", "editor", "true")
    assert "No changes" in shell("edit", "architecture.yaml")


def test_viewer(run, monkeypatch):
    server = ThreadingHTTPServer(
        ("127.0.0.1", 0), handler(Path("architecture.yaml"), True)
    )
    worker = threading.Thread(target=server.serve_forever)
    worker.start()

    def get(path, mime=None):
        with urlopen(
            f"http://127.0.0.1:{server.server_port}/{path}", timeout=5
        ) as response:
            if mime:
                assert response.headers.get_all("Content-Type") == [mime]
            return response.read()

    try:
        assert b"location.reload" in get("", "text/html; charset=utf-8")
        # Requests must use the assets captured when the handler was created.
        monkeypatch.setattr("archiyaml.preview.ASSETS", Path("missing"))
        for asset, mime in (
            ("main.js", "text/javascript"),
            ("styles.css", "text/css"),
            ("brand.svg", "image/svg+xml"),
            ("media/inter-latin-wght-normal.woff2", "font/woff2"),
        ):
            assert get(asset + "?version=1", mime) == get(asset, mime)
        model = json.loads(get("model.json", "application/json"))
        assert model["data"]["model"]["id"] == "order-demo"
        before = get("revision")
        run("edit", "obj", "tracking", "--title", "Tracking v2")
        assert get("revision") != before
        for unknown in ("elements/tracking.yaml", "other.js", "media/../main.js"):
            with pytest.raises(HTTPError, match="404"):
                get(unknown)
        Path("architecture.yaml").write_text("private draft: [")
        with pytest.raises(HTTPError) as error:
            get("model.json")
        assert error.value.code == 422
        assert error.value.reason == "Unable to load preview model"
    finally:
        server.shutdown()
        server.server_close()
        worker.join()


def test_wizard(run, monkeypatch):
    answers = iter(
        [
            "application",
            "ApplicationService",
            "notify",
            "Notify",
            "Platform",
            "services",
        ]
    )
    monkeypatch.setattr("sys.stdin.isatty", lambda: True)
    monkeypatch.setattr("builtins.input", lambda _: next(answers))
    run("add", "object")
    assert "notify" in run("view", "services", "--json")
