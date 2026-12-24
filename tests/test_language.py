import json
import subprocess

from archiyaml.language import complete, diagnostics


def test_relationship_completion():
    endpoints = [
        "kind: ApplicationService\nmetadata: {name: api}",
        "kind: BusinessProcess\nmetadata: {name: work}",
    ]
    choices = complete("kind: \nsource: api\ntarget: work", {"line": 0}, endpoints)
    assert "Serving" in {x["label"] for x in choices}
    assert "Assignment" not in {x["label"] for x in choices}
    assert complete("source: ", {"line": 0}, endpoints)[0]["label"] == "api"
    assert diagnostics("bad: [")
    assert diagnostics("apiVersion: archiyaml/v1\nkind: Node")


def test_language_server():
    def message(method, params, **kwargs):
        data = json.dumps(
            {"method": method, "params": params, "jsonrpc": "2.0", **kwargs}
        ).encode()
        return f"Content-Length: {len(data)}\r\n\r\n".encode() + data

    doc = {"uri": "file:///test.yaml"}
    wire = message("initialize", {}, id=1)
    wire += message(
        "textDocument/didOpen",
        {"textDocument": {**doc, "text": "kind: Node\napiVersion: archiyaml/v1"}},
    )
    wire += message(
        "textDocument/hover",
        {"textDocument": doc, "position": {"line": 0, "character": 7}},
        id=2,
    )
    wire += message("shutdown", {}, id=3) + message("exit", {})
    result = subprocess.run(
        ["archiyaml", "lsp"], input=wire, capture_output=True, check=True, timeout=10
    )
    messages = []
    raw = result.stdout
    while raw:
        header, body = raw.split(b"\r\n\r\n", 1)
        size = int(header.split(b":")[1])
        messages.append(json.loads(body[:size]))
        raw = body[size:]
    assert messages[0]["result"]["capabilities"]["hoverProvider"]
    assert messages[1]["params"]["diagnostics"]
    assert "Node" in messages[2]["result"]["contents"]["value"]
    assert messages[3]["result"] is None


def test_incomplete_documents_do_not_break_completion():
    buffers = ["kind: []\nmetadata: {name: api}", "elements: [{id: work, type: {}}]"]
    assert complete("source: ", {"line": 0}, buffers) == []
    assert complete("apiVersion: ", {"line": 0}, buffers)[0]["label"] == "archiyaml/v1"
    assert complete("kind: \nsource: api\ntarget: work", {"line": 0}, buffers)
