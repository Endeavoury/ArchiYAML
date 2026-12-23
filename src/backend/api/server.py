"""Read-only JSON API. Each request loads a fresh ArchiYAML snapshot."""

import os
from pathlib import Path

from flask import Flask, abort, jsonify, request
from werkzeug.exceptions import HTTPException

from archiyaml import (
    describe_kind,
    get_element,
    get_neighbors,
    list_types,
    list_views,
    resolve_view,
    store,
    with_kind_context,
)
from archiyaml.analysis import impact
from archiyaml.diagnostics import diagnostics

from .collaboration import features, shared_snapshot
from .reports import report
from .workspace import filenames, uploaded_project, validated_project

app = Flask(__name__, static_folder=None)
app.register_blueprint(features)
app.config.update(
    MODELS=Path(os.environ.get("ARCHIYAML_MODELS", "/models")),
    MAX_CONTENT_LENGTH=8 * 1024 * 1024,
)


@app.after_request
def headers(response):
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Cache-Control"] = "no-store"
    return response


@app.errorhandler(HTTPException)
def http_error(error):
    response = error.get_response()
    payload = {"error": error.description}
    if error.code == 422:
        payload["diagnostics"] = diagnostics(
            {
                "errors": error.description.split("\n")
                if "\n" in error.description and "fix YAML" not in error.description
                else [error.description],
                "warnings": [],
            },
            request.view_args.get("name", "upload") if request.view_args else "upload",
        )
    response.data = app.json.dumps(payload)
    response.content_type = "application/json"
    return response


@app.get("/")
@app.get("/api")
def index():
    return jsonify(
        name="ArchiYAML API",
        mcp={"transport": "streamable-http", "path": "/mcp", "readOnly": True},
        endpoints=sorted(
            f"{method} {rule.rule}"
            for rule in app.url_map.iter_rules()
            for method in rule.methods
            if method in {"GET", "POST"}
        ),
    )


@app.get("/api/health")
def health():
    return jsonify(status="ok")


@app.get("/api/projects")
def projects():
    return jsonify(filenames(app.config["MODELS"]))


def read_project(name, root=None):
    return validated_project(root or app.config["MODELS"], name)


def snapshot(name, root=None):
    if name == store.NAME and os.getenv("ARCHIYAML_DB"):
        return shared_snapshot()
    model, warnings = read_project(name, root)
    options = {"chat": True} if os.getenv("ARCHIYAML_OLLAMA_MODEL") else {}
    return jsonify(**with_kind_context(model), warnings=warnings, **options)


@app.get("/api/model")
def legacy_model():
    return snapshot(request.args.get("name"))


@app.get("/api/projects/<name>")
def project(name):
    return snapshot(name)


@app.get("/api/projects/<name>/views")
def views(name):
    model, warnings = read_project(name)
    return jsonify(data=list_views(model), warnings=warnings)


@app.get("/api/projects/<name>/views/<ident>")
def view(name, ident):
    model, warnings = read_project(name)
    try:
        selected = resolve_view(model, ident)
    except KeyError:
        abort(404, f"Unknown view {ident}")
    return jsonify(**with_kind_context(selected), warnings=warnings)


@app.get("/api/projects/<name>/elements", defaults={"section": "elements"})
@app.get("/api/projects/<name>/relationships", defaults={"section": "relationships"})
def records(name, section):
    model, warnings = read_project(name)
    items = model[section]
    if kind := request.args.get("kind"):
        items = [item for item in items if item["type"] == kind]
    return jsonify(data=items, warnings=warnings)


@app.get("/api/projects/<name>/elements/<ident>")
def element(name, ident):
    model, warnings = read_project(name)
    try:
        item = get_element(model, ident)
    except KeyError:
        abort(404, f"Unknown element {ident}")
    return jsonify(data=item, warnings=warnings)


@app.get("/api/projects/<name>/relationships/<ident>")
def relationship(name, ident):
    model, warnings = read_project(name)
    for link in model["relationships"]:
        if link["id"] == ident:
            return jsonify(data=link, warnings=warnings)
    abort(404, f"Unknown relationship {ident}")


@app.get("/api/projects/<name>/neighbors/<ident>")
def neighbors(name, ident):
    model, warnings = read_project(name)
    try:
        links = get_neighbors(model, ident)
    except KeyError:
        abort(404, f"Unknown element or relationship {ident}")
    return jsonify(data=links, warnings=warnings)


@app.get("/api/types")
def types():
    return jsonify(list_types())


@app.get("/api/kinds/<kind>")
def kind_info(kind):
    try:
        return jsonify(describe_kind(kind))
    except ValueError:
        abort(404, f"Unknown kind {kind}")


@app.post("/api/open")
def open_project():
    """Accept the selected project and its sibling element folders for one request."""
    payload = request.get_json()
    if (
        not isinstance(payload, dict)
        or not isinstance(files := payload.get("files"), dict)
        or len(files) > 1000
    ):
        return jsonify(error="Choose up to 1,000 YAML files."), 400
    for name, content in files.items():
        parts = name.split("/")
        if (
            len(parts) > 2
            or any(p in {"", ".", ".."} for p in parts)
            or "\\" in name
            or "\x00" in name
            or not name.endswith((".yaml", ".yml"))
            or not isinstance(content, str)
        ):
            return jsonify(error="Invalid YAML path or contents."), 400
    model, warnings = uploaded_project(files, payload.get("name"))
    return jsonify(**with_kind_context(model), warnings=warnings)


@app.get("/api/projects/<name>/impact/<ident>")
def trace(name, ident):
    model, warnings = read_project(name)
    args = request.args
    try:
        data = impact(
            model,
            ident,
            int(args.get("depth", 5)),
            args.get("direction", "downstream"),
            args.get("kind"),
            args.get("target"),
            int(args.get("limit", 100)),
        )
    except ValueError as exc:
        abort(400, str(exc))
    except KeyError as exc:
        abort(404, str(exc))
    return jsonify(data=data, warnings=warnings)


@app.get("/api/projects/<name>/quality")
def quality_report(name):
    return jsonify(report(*read_project(name)))
