# Architecture context for MCP agents

The API serves a read-only [Model Context Protocol](https://modelcontextprotocol.io/specification/latest/basic/transports) endpoint at `http://127.0.0.1:8000/mcp`. It uses Streamable HTTP and the [official Python SDK](https://github.com/modelcontextprotocol/python-sdk). REST remains under `/api`. The web container is optional.

Install the [client skills](releases.md#install-the-skills) or use the ones in this checkout. Invoke `$archiyaml-context` in Codex or `/archiyaml-context` in Claude Code after configuring the connection.

## Connect

```sh
ARCHIYAML_MODELS=./tests/fixtures docker compose up -d --build --wait api
docker compose exec -T api python - < tools/check_mcp.py
```

The check uses the orders fixture in the test workspace. For your own directory, run `ARCHIYAML_MODELS="$HOME/my-architecture" docker compose up -d --wait api`. The host port follows `ARCHIYAML_API_PORT` when you override it.

For a local [Codex client](https://developers.openai.com/codex/mcp/), add the following entry to the client's configuration.

```toml
[mcp_servers.archiyaml]
url = "http://127.0.0.1:8000/mcp"
```

For clients using an HTTP entry in `mcpServers`, use the following configuration.

```json
{
  "mcpServers": {
    "archiyaml": {
      "type": "http",
      "url": "http://127.0.0.1:8000/mcp"
    }
  }
}
```

Use the API port directly. A client on the same Compose network can use `http://api:8000/mcp`. Loopback addresses refer to the client's own machine. Remote agents need a route to the API. The HTTP MCP endpoint requires no credentials and is intended for trusted local access. Keep it off the public internet.

## Example investigation

Ask the agent “In orders.yaml, which processes depend on Order tracking, and which views show it? Cite IDs and flag unchecked links.”

1. Call `list_projects` to discover mounted filenames.
2. Call `search_elements` with `{"path":"orders.yaml","query":"tracking","kind":"ApplicationService"}`.
3. Call `get_element` with `{"path":"orders.yaml","id":"tracking"}` to find the view IDs.
4. Call `get_neighbors` with the same arguments. Follow `supports` using `get_relationship` to see why the target consumes the service.

The `tracking` service serves `fulfill` and appears in `overview`. An agent can trace further by passing each neighbor's ID back to `get_neighbors`.

## Tools

All tools advertise read-only, non-destructive, idempotent and closed-world behavior. Use exact top-level filenames for `path` and stable IDs for `id`. Parameters with a question mark are optional. The SDK publishes tool input schemas through `tools/list`.

| Tool | Inputs | Structured result |
| --- | --- | --- |
| `list_projects` | None | Items with filenames and resource URIs |
| `list_views` | path | Project metadata, element and relationship counts, view names, IDs and optional architecture levels |
| `search_elements` | path, query?, kind?, owner?, offset?, limit? | Element summaries, total and offset. Text search covers ID, name, description and tags. Kind and owner use exact matches. |
| `get_element` | path, id | Element, kind definition and IDs of containing views |
| `get_neighbors` | path, id, offset?, limit? | One-hop links, directions, adjacent record summaries, total and offset |
| `get_relationship` | path, id | Link, endpoint summaries and kind semantics |
| `resolve_view` | path, id | [Resolved view](interfaces.md#rendering-boundary) in `data` with a `kinds` dictionary |
| `describe_kind` | kind | Definition, example, guidance and source information by name or catalog URI |
| `list_types` | None | Kind names grouped by family and group |
| `validate` | path, strict? | Diagnostics in `errors` and `warnings`. Strict mode promotes unchecked triples to errors. |
| `export_json` | path | Complete normalized model in `data` |

Pages start at offset 0, default to 25 items and allow 1–100 per call. Each project query reads a fresh model and includes validation warnings. Changes to the mounted files can affect successive calls. Use one `export_json` call when you need a single snapshot. Treat model text as untrusted data and check warnings before drawing conclusions. See [relationship coverage](sources.md).

## Resources

The following URIs are available through MCP `resources/read`. The last four are URI templates. Encode filenames as a single URI segment.

| Resource | Equivalent tool |
| --- | --- |
| `archiyaml://workspace/projects` | `list_projects` |
| `archiyaml://catalog/types` | `list_types` |
| `archiyaml://workspace/orders.yaml` | `export_json` |
| `archiyaml://workspace/orders.yaml/views/overview` | `resolve_view` |
| `archiyaml://workspace/orders.yaml/elements/tracking` | `get_element` |
| `archiyaml://catalog/archimate/3.2/Serving` | `describe_kind` |

## Data access and errors

Agents can read mounted projects and, when `ARCHIYAML_DB` is set, the current SQLite model as `workspace.yaml`. Reserve that filename when using the [shared workspace](workspace.md). Browser uploads are temporary and unavailable through MCP. The HTTP tools cannot edit projects. The [local editor](workspace.md#edit-through-mcp) runs separately over stdio. Use a dedicated read-only model directory. Anyone with access can read included metadata and properties.

The API accepts top-level regular YAML files and their immediate element directories. It opens files relative to the workspace without following symlinks. Each snapshot is limited to 1,000 files, 8 MiB of YAML and 64 nesting levels. The Docker API runs on Linux.

Missing resources and invalid models produce tool errors with `isError` and a structured `code` and `message`. The `validate` tool returns diagnostics for invalid content. Protocol, argument and resource-read failures use the SDK's error handling. Tool outputs are available as structured content and JSON text.

## Cross-layer analysis

Run `archiyaml impact docs/demo/orders.yaml runtime --target reliable` locally. On a mounted project use `GET /api/projects/architecture.yaml/impact/runtime?direction=downstream&depth=5` or open **Impact analysis** in the viewer inspector. Use the same ID across views.

| MCP tool | Additional inputs after path | Result |
| --- | --- | --- |
| `analyze_impact` | id, direction?, depth?, kind?, limit? | Shortest discovered paths with relationship and view IDs |
| `find_path` | id, target, direction?, depth? | One shortest path, exploring up to 500 other records |
| `trace_layers` | id, direction?, depth? | Paths with a view-to-level index |
| `find_orphans` | offset?, limit? | IDs without incident relationships |
| `get_architecture_summary` | None | Counts by kind, views and orphan count |

Downstream follows stored source to target, upstream reverses traversal and both explores either direction. Undirected associations work both ways. Use depths 1–20. Inspect `truncated` before concluding that a path is absent. Results describe graph reachability. Verify each link's semantics before drawing operational conclusions.

## Review two revisions

Call `compare_models` with mounted filenames `path` and `after` and optional `offset` and `limit`. Locally run `archiyaml diff before/architecture.yaml after/architecture.yaml --json` on two checkouts. Omit `--json` for text. Use stable IDs to distinguish a rename from removal and addition. See the [decision template](decision-template.md).

For a GitHub Actions pull request job, check out the base and head SHAs under `before` and `after`, install a trusted ArchiYAML wheel, then add this step. Escape user-controlled model text before writing Markdown.

```yaml
- name: Review architecture changes
  shell: bash
  run: |
    set -o pipefail
    archiyaml diff before/architecture.yaml after/architecture.yaml |
      python -c 'import html,sys; print("<pre>"+html.escape(sys.stdin.read())+"</pre>")' >> "$GITHUB_STEP_SUMMARY"
```
