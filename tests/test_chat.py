import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from threading import Thread
from types import SimpleNamespace

import pytest

from archiyaml import chat, load
from archiyaml.cli import main
from archiyaml.io import DATA


@pytest.fixture
def settings(tmp_path, monkeypatch):
    path = tmp_path / "config" / "chat.json"
    monkeypatch.setattr(chat, "SETTINGS", path)
    monkeypatch.delenv("ARCHIYAML_CHAT_API_KEY", raising=False)
    return path


def inputs(monkeypatch, *lines):
    lines = iter(lines)
    monkeypatch.setattr("builtins.input", lambda prompt: next(lines))


def test_local_first_run_repairs_refines_and_saves(
    tmp_path, monkeypatch, settings, capsys
):
    requests = []
    original = load(DATA / "starter.yaml")
    revised = json.loads(json.dumps(original))
    revised["model"]["name"] = "Parcel tracking"
    proposals = [{"format": "bad"}, original, revised, None]

    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            assert self.path == "/v1/chat/completions"
            assert "Authorization" not in self.headers
            requests.append(
                json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            )
            message = json.dumps(
                {"reply": "Proposed changes", "model": proposals.pop(0)}
            )
            self.send_response(200)
            self.end_headers()
            self.wfile.write(
                json.dumps({"choices": [{"message": {"content": message}}]}).encode()
            )

    with HTTPServer(("127.0.0.1", 0), Handler) as server:
        worker = Thread(target=server.serve_forever, daemon=True)
        worker.start()
        base = f"http://127.0.0.1:{server.server_port}/v1"
        output = tmp_path / "draft"
        try:
            inputs(
                monkeypatch,
                "4",
                base,
                "local-model",
                "Model orders",
                "Rename to Parcel tracking",
                "Explain it",
                "/show",
                "/save",
                "/clear",
                "/save",
                "/quit",
            )
            assert main(["chat", "-o", str(output)]) == 0
        finally:
            server.shutdown()
            worker.join()
    assert json.loads(settings.read_text()) == {
        "provider": "compatible",
        "base": base,
        "model": "local-model",
    }
    assert len(requests) == 4
    assert "Fix the proposal" in requests[1]["messages"][-1]["content"]
    assert original["model"]["name"] in requests[2]["messages"][0]["content"]
    assert revised["model"]["name"] in requests[3]["messages"][0]["content"]
    saved = load(output / "architecture.yaml")
    for model in (saved, revised):
        model["elements"].sort(key=lambda element: element["id"])
    assert saved == revised
    assert "No draft yet" in capsys.readouterr().out


@pytest.mark.parametrize(
    ("choice", "provider", "host", "route"),
    [
        ("1", "openai", "api.openai.com", "/v1/chat/completions"),
        ("2", "claude", "api.anthropic.com", "/v1/messages"),
        (
            "3",
            "gemini",
            "generativelanguage.googleapis.com",
            "/v1beta/openai/chat/completions",
        ),
    ],
)
def test_provider_setup_and_session(
    monkeypatch, settings, choice, provider, host, route, capsys
):
    key = chat.PROVIDERS[provider][2]
    monkeypatch.setenv(key, "test-secret")
    inputs(monkeypatch, choice, "my-model")
    assert main(["chat", "setup"]) == 0
    assert "test-secret" not in settings.read_text()
    calls = []

    def request(method, path, body, headers):
        calls.append(path)
        assert method == "POST" and path == route
        payload = json.loads(body)
        assert payload["model"] == "my-model"
        assert payload["messages"][-1]["content"] == "Hello"
        if provider == "claude":
            assert headers["x-api-key"] == "test-secret" and payload["system"]
        else:
            assert headers["Authorization"] == "Bearer test-secret"
            assert payload["messages"][0]["role"] == "system"

    def connect(name, port, timeout):
        assert name == host
        reply = json.dumps({"reply": "What should we model?", "model": None})
        data = (
            {"content": [{"type": "text", "text": reply}]}
            if provider == "claude"
            else {"choices": [{"message": {"content": reply}}]}
        )
        return SimpleNamespace(
            request=request,
            getresponse=lambda: SimpleNamespace(
                status=200, read=lambda n: json.dumps(data)
            ),
            close=lambda: None,
        )

    monkeypatch.setattr(chat, "HTTPSConnection", connect)
    inputs(monkeypatch, "Hello", "/quit")
    assert main(["chat"]) == 0
    assert calls == [route]
    out = capsys.readouterr().out
    assert "What should we model?" in out and "test-secret" not in out


def test_decline_file_and_reject_invalid_draft(settings, monkeypatch, tmp_path, capsys):
    inputs(monkeypatch, "1", "model")
    assert main(["chat", "setup"]) == 0
    monkeypatch.setenv("OPENAI_API_KEY", "test")
    output = tmp_path / "untouched"
    calls = []

    def invalid(*args):
        calls.append(1)
        return "invalid data"

    monkeypatch.setattr(chat, "complete", invalid)
    inputs(monkeypatch, "n")
    assert main(["chat", "--file", "tests/fixtures/orders.yaml"]) == 0
    assert calls == []
    inputs(monkeypatch, "Propose a model", "/save", "/quit")
    assert main(["chat", "--output", str(output)]) == 0
    assert len(calls) == 3
    assert not output.exists()
    assert "No valid proposal" in capsys.readouterr().out


def test_chat_preserves_existing_project(settings, monkeypatch, tmp_path, capsys):
    inputs(
        monkeypatch, "4", "http://localhost:11434/v1", "local", "y", "/save", "/quit"
    )
    existing = tmp_path / "architecture.yaml"
    existing.write_text("unchanged")
    assert (
        main(["chat", "--file", "tests/fixtures/orders.yaml", "-o", str(tmp_path)]) == 0
    )
    assert existing.read_text() == "unchanged"
    assert "Could not save" in capsys.readouterr().out


@pytest.mark.parametrize(
    "base",
    [
        "http://example.org/v1",
        "https://user:password@host/",
        "https://host/?key=value",
        "file:///tmp/",
    ],
)
def test_invalid_endpoints(base):
    with pytest.raises(ValueError):
        chat.endpoint(base)


def test_api_failure_does_not_disclose_key(monkeypatch):
    connection = SimpleNamespace(
        request=lambda *args: None,
        getresponse=lambda: SimpleNamespace(status=401),
        close=lambda: None,
    )
    monkeypatch.setattr(chat, "HTTPSConnection", lambda *a, **kw: connection)
    with pytest.raises(ValueError, match="401") as exc:
        chat.complete("openai", "https://api.openai.com/v1", "test", "secret", "", [])
    assert "secret" not in str(exc.value)


def test_undo_restores_draft_and_context(settings, monkeypatch, tmp_path, capsys):
    original = load(DATA / "starter.yaml")
    revised = load(DATA / "starter.yaml")
    revised["model"]["name"] = "Second draft"
    proposals = iter([original, revised, None])
    messages = []

    def answer(*args):
        messages.append(args[-1])
        return json.dumps({"reply": "OK", "model": next(proposals)})

    monkeypatch.setattr(chat, "complete", answer)
    inputs(
        monkeypatch,
        "4",
        "http://localhost:11434/v1",
        "local",
        "start",
        "rename",
        "/diff",
        "/undo",
        "continue",
        "/save",
        "/quit",
    )
    assert main(["chat", "-o", str(tmp_path / "result")]) == 0
    assert "Second draft" in capsys.readouterr().out
    assert "rename" not in str(messages[-1])
    assert load(tmp_path / "result" / "architecture.yaml")["model"] == original["model"]


def test_new_session_uses_hidden_prompt_without_saving_secret(settings, monkeypatch):
    inputs(monkeypatch, "gemini", "enabled-model", "hello", "/quit")
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.setattr(chat.sys.stdin, "isatty", lambda: True)
    monkeypatch.setattr(chat, "getpass", lambda prompt: "session-secret")
    keys = []

    def answer(provider, base, model, key, system, messages):
        keys.append(key)
        return '{"reply":"hello","model":null}'

    monkeypatch.setattr(chat, "complete", answer)
    assert main(["chat"]) == 0
    assert keys == ["session-secret"]
    assert "session-secret" not in settings.read_text()


def test_malformed_key_is_not_echoed():
    with pytest.raises(ValueError, match="API key") as exc:
        chat.complete(
            "openai", "https://api.openai.com/v1", "test", "secret\nvalue", "", []
        )
    assert "secret" not in str(exc.value)
