# ArchiYAML HTTP API

Query models, inspect individual elements and follow relationships in the ArchiYAML HTTP API. Start with the list of available projects.

Use the API directly at [http://127.0.0.1:8000/api](http://127.0.0.1:8000/api). It returns JSON and runs independently of the website. The following commands mount test fixtures read-only. Substitute your own model directory for regular use.

Agents can also use [MCP over Streamable HTTP](mcp.md) on the same API server at `/mcp`.

## Read a model

```sh
ARCHIYAML_MODELS=./tests/fixtures docker compose up -d --build --wait api
api=http://127.0.0.1:8000/api
curl -fsS "$api/projects"
curl -fsS "$api/projects/orders.yaml/views"
curl -fsS "$api/projects/orders.yaml/views/overview"
curl -fsS "$api/projects/orders.yaml/elements?kind=ApplicationService"
curl -fsS "$api/projects/orders.yaml/elements/tracking"
curl -fsS "$api/projects/orders.yaml/neighbors/tracking"
curl -fsS "$api/projects/orders.yaml/relationships/supports"
curl -fsS "$api/kinds/Serving"
```

For example, the neighbors request returns the other endpoint and the relationship ID for each incident relationship.

```json
{
  "data": [{"ref": "fulfill", "relationship": "supports"}],
  "warnings": []
}
```

Use a filename from `GET /api/projects` as `{file}`, including its extension. URL-encode each path segment. IDs are stable and case-sensitive. Each project request reloads and validates the whole mounted model. Responses include `data` and an array of validation `warnings`. Full project and resolved view responses also include a `kinds` dictionary with [kind definitions](interfaces.md#kind-context).

| GET path | Result |
| --- | --- |
| `/api` | Endpoint directory |
| `/api/health` | API process health |
| `/api/projects` | Array of top-level YAML filenames |
| `/api/projects/{file}` | [Normalized model](../src/contract/model.schema.json), context and warnings |
| `/api/projects/{file}/views` | Declared view IDs, names and optional architecture level |
| `/api/projects/{file}/views/{id}` | [Resolved view](../src/contract/resolved.schema.json), context and warnings |
| `/api/projects/{file}/elements` | Elements and junctions, optionally filtered with `?kind=BusinessProcess` |
| `/api/projects/{file}/elements/{id}` | One element or junction |
| `/api/projects/{file}/relationships` | Relationships, optionally filtered with `?kind=Serving` |
| `/api/projects/{file}/relationships/{id}` | One relationship with source and target IDs |
| `/api/projects/{file}/neighbors/{id}` | Neighbor and link IDs for an element or relationship |
| `/api/types` | Full type registry |
| `/api/kinds/{kind}` | One kind description, for example `ApplicationService` |

The previous `GET /api/model?name=orders.yaml` remains available. The website proxies these routes under `/api` on port 8080. Direct service calls use port 8000. Browser clients on other origins should use a same-origin proxy.

## Validate a temporary project

`POST /api/open` accepts a JSON object with `name` and `files`. Supply the project filename and a mapping from relative file paths to YAML text. Only top-level files and one subdirectory level are accepted. Each request is limited to 1,000 files and 8 MiB including the JSON encoding.

```sh
python - <<'PY'
import json
from pathlib import Path
from urllib.request import Request, urlopen

root = Path("tests/fixtures")
paths = [root / "orders.yaml", *(root / "orders-elements").glob("*.yaml")]
files = {str(path.relative_to(root)): path.read_text() for path in paths}
body = json.dumps({"name": "orders.yaml", "files": files}).encode()
request = Request("http://127.0.0.1:8000/api/open", data=body,
                  headers={"Content-Type": "application/json"})
print(json.load(urlopen(request))["data"]["model"])
PY
```

The response has the same structure as a full project request. The API resolves uploaded files in memory for that request. Uploaded projects are never added to the mounted catalog.

## Access and errors

Both ports bind to loopback by default. Model reads and temporary uploads require no credentials. With SQLite enabled, record edits, layout changes and activity history require a bearer edit token. Revision checks and the event stream remain readable without a token. Mount a dedicated directory containing only models intended for readers. Do not expose either service publicly without access controls.

Errors use a JSON object with an `error` message. Check the HTTP status before reading `data`. Invalid uploads return 400, missing resources 404, oversized requests 413, unsupported content types 415 and invalid models 422. An unavailable model directory returns 503. Unchecked relationship triples produce warnings in successful responses. Use the CLI's strict mode for release checks.

## Workspace extensions

The [workspace guide](workspace.md) covers optional database and AI settings. A database snapshot adds integer `revision` and boolean `editable` and `chat` fields. `GET /api/workspace/revision` returns the latest revision. `POST /api/workspace/layout` accepts a bearer token and JSON containing `revision`, `view` and `bounds` keyed by visible node ID. Success returns a new revision. Unauthorized and stale edits return 403 and 409 respectively.

`GET /api/workspace/events` streams revision numbers as server-sent events on the ASGI service. `GET /api/workspace/activity` returns the 50 most recent revision, timestamp and action tuples. `POST /api/workspace/record` accepts a JSON object such as `{"revision":1,"id":"tracking","fields":{"name":"Parcel tracking"}}`. Only nonblank names and descriptions of up to 4,096 characters are accepted. Activity and record endpoints require a bearer edit token. A stale revision must be reloaded before retrying.

`POST /api/projects/<name>/chat` accepts `question` and `view` and returns `answer`, `ids` and `warnings` when enabled. See also [impact analysis](mcp.md#cross-layer-analysis) and the [quality report](governance.md#apply-a-policy).
