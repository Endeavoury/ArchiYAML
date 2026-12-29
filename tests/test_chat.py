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
        def do_GET(self):
            assert self.path == "/v1/models"
            assert "Authorization" not in self.headers
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b'{"data":[{"id":"local-model"}]}')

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
                "1",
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
    catalog_path = "/v1beta/models" if provider == "gemini" else "/v1/models"
    calls = []
    catalog = (
        {
            "models": [
                {"name": "models/skip", "supportedGenerationMethods": ["embedContent"]},
                {
                    "name": "models/my-model",
                    "supportedGenerationMethods": ["generateContent"],
                },
            ]
        }
        if provider == "gemini"
        else {"data": [{"id": "my-model"}]}
    )

    def request(method, path, body, headers):
        calls.append(path)
        if method == "GET":
            assert path == catalog_path and body is None
            if provider == "gemini":
                assert headers["x-goog-api-key"] == "test-secret"
            elif provider == "claude":
                assert headers["x-api-key"] == "test-secret"
            else:
                assert headers["Authorization"] == "Bearer test-secret"
            return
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
                status=200,
                read=lambda n: json.dumps(
                    catalog if calls[-1] == catalog_path else data
                ),
            ),
            close=lambda: None,
        )

    monkeypatch.setattr(chat, "HTTPSConnection", connect)
    inputs(monkeypatch, choice, "1")
    assert main(["chat", "setup"]) == 0
    assert "test-secret" not in settings.read_text()
    assert json.loads(settings.read_text())["model"] == "my-model"
    inputs(monkeypatch, "Hello", "/quit")
    assert main(["chat"]) == 0
    assert calls == [catalog_path, route]
    out = capsys.readouterr().out
    assert "What should we model?" in out and "test-secret" not in out


def test_decline_file_and_reject_invalid_draft(settings, monkeypatch, tmp_path, capsys):
    monkeypatch.setenv("OPENAI_API_KEY", "test")
    monkeypatch.setattr(chat, "available_models", lambda *a: ["model"])
    inputs(monkeypatch, "1", "model")
    assert main(["chat", "setup"]) == 0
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
    monkeypatch.setattr(chat, "available_models", lambda *a: ["local"])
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
    monkeypatch.setattr(chat, "available_models", lambda *a: ["local"])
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
    prompts = []

    def hidden(prompt):
        prompts.append(prompt)
        return "session-secret"

    monkeypatch.setattr(chat, "getpass", hidden)

    def discover(provider, base, key):
        assert key == "session-secret"
        return ["enabled-model"]

    monkeypatch.setattr(chat, "available_models", discover)
    keys = []

    def answer(provider, base, model, key, system, messages):
        keys.append(key)
        return '{"reply":"hello","model":null}'

    monkeypatch.setattr(chat, "complete", answer)
    assert main(["chat"]) == 0
    assert len(prompts) == 1
    assert keys == ["session-secret"]
    assert "session-secret" not in settings.read_text()


def test_malformed_key_is_not_echoed():
    with pytest.raises(ValueError, match="API key") as exc:
        chat.complete(
            "openai", "https://api.openai.com/v1", "test", "secret\nvalue", "", []
        )
    assert "secret" not in str(exc.value)


@pytest.mark.parametrize(
    ("provider", "parameter"),
    [("openai", "after"), ("claude", "after_id"), ("gemini", "pageToken")],
)
def test_model_pages(monkeypatch, provider, parameter):
    paths = []

    def get(name, base, key, route):
        paths.append(route)
        more = len(paths) == 1
        if provider == "gemini":
            return {
                "models": [
                    {
                        "name": "models/" + model,
                        "supportedGenerationMethods": ["generateContent"],
                    }
                    for model in (["z"] if more else ["a", "z"])
                ],
                "nextPageToken": "a+b" if more else "",
            }
        return {
            "data": [{"id": model} for model in (["z"] if more else ["a", "z"])],
            "has_more": more,
            "last_id": "a+b",
        }

    monkeypatch.setattr(chat, "request", get)
    assert chat.available_models(provider, chat.PROVIDERS[provider][1], "secret") == [
        "a",
        "z",
    ]
    assert paths == ["/models", "/models?" + parameter + "=a%2Bb"]


def test_model_picker_search_and_pages(monkeypatch, capsys):
    models = [f"gpt-{i}" for i in range(20)] + ["special-mini"]
    inputs(monkeypatch, "/next", "/prev", "999", "missing", "mini", "1")
    assert chat.choose_model(chat.console(chat.sys.stdout), models) == "special-mini"
    out = capsys.readouterr().out
    assert "special-mini" in out and "No match" in out


def test_discovery_errors_preserve_existing_settings(monkeypatch, settings, capsys):
    settings.parent.mkdir()
    settings.write_text('{"provider":"openai","model":"previous"}')
    monkeypatch.setenv("OPENAI_API_KEY", "test-secret")
    connection = SimpleNamespace(
        request=lambda *args: None,
        getresponse=lambda: SimpleNamespace(status=401),
        close=lambda: None,
    )
    monkeypatch.setattr(chat, "HTTPSConnection", lambda *a, **kw: connection)
    inputs(monkeypatch, "1")
    assert main(["chat", "setup"]) == 1
    assert json.loads(settings.read_text())["model"] == "previous"
    assert "test-secret" not in str(capsys.readouterr())


def test_compatible_without_catalog(monkeypatch, settings):
    connection = SimpleNamespace(
        request=lambda *args: None,
        getresponse=lambda: SimpleNamespace(status=404),
        close=lambda: None,
    )
    monkeypatch.setattr(chat, "HTTPConnection", lambda *a, **kw: connection)
    inputs(monkeypatch, "4", "http://localhost:8080/v1", "private-model")
    assert main(["chat", "setup"]) == 0
    assert json.loads(settings.read_text())["model"] == "private-model"


def test_repeated_model_cursor_stops(monkeypatch):
    monkeypatch.setattr(
        chat, "request", lambda *a: {"data": [], "has_more": True, "last_id": "loop"}
    )
    with pytest.raises(ValueError, match="pagination"):
        chat.available_models("openai", "https://example.org/v1", "test")


def test_switch_session_model_preserves_setup(monkeypatch, settings):
    monkeypatch.setenv("OPENAI_API_KEY", "test")
    monkeypatch.setattr(chat, "available_models", lambda *a: ["alpha", "beta"])
    used = []

    def answer(provider, base, model, key, system, messages):
        used.append((model, len(messages)))
        return '{"reply":"hello","model":null}'

    monkeypatch.setattr(chat, "complete", answer)
    inputs(monkeypatch, "1", "1", "hello", "/model", "2", "continue", "/quit")
    assert main(["chat"]) == 0
    assert used == [("alpha", 1), ("beta", 3)]
    assert json.loads(settings.read_text())["model"] == "alpha"


def test_filters_non_chat_models_and_rejects_empty_access(monkeypatch):
    catalog = {
        "data": [
            {"id": "text-embedding-large"},
            {"id": "gpt-image-1"},
            {"id": "gpt-chat"},
            {"id": "gpt-chat"},
        ]
    }
    monkeypatch.setattr(chat, "request", lambda *a: catalog)
    assert chat.available_models("openai", "https://example.org/v1", "test") == [
        "gpt-chat"
    ]
    catalog["data"] = []
    with pytest.raises(ValueError, match="No chat models"):
        chat.available_models("openai", "https://example.org/v1", "test")
