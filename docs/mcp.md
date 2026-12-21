# Architecture context for MCP agents

The API serves a read-only [Model Context Protocol](https://modelcontextprotocol.io/specification/latest/basic/transports) endpoint at `http://127.0.0.1:8000/mcp`. It uses Streamable HTTP and the [official Python SDK](https://github.com/modelcontextprotocol/python-sdk). REST remains under `/api`. The web container is optional.

## Connect

```sh
docker compose up -d --build --wait api
docker compose exec -T api python - < tools/check_mcp.py
```

The check uses the default example workspace. For your own directory, run `ARCHYAML_MODELS="$HOME/my-architecture" docker compose up -d --wait api`. The host port follows `ARCHYAML_API_PORT` when you override it.

For a local [Codex client](https://developers.openai.com/codex/mcp/), add the following entry to the client's configuration.

```toml
[mcp_servers.archyaml]
url = "http://127.0.0.1:8000/mcp"
```

For clients using an HTTP entry in `mcpServers`, use the following configuration.

```json
{
  "mcpServers": {
    "archyaml": {
      "type": "http",
      "url": "http://127.0.0.1:8000/mcp"
    }
  }
}
```

Use the API port directly. A client on the same Compose network can use `http://api:8000/mcp`. Loopback addresses refer to the client's own machine. Remote agents need a route to the API. This installation has no authentication and is intended for trusted local access. Keep it off the public internet.

## Example investigation

Ask the agent “In intelligence.yaml, who owns the briefing service, which processes depend on it, and which views show it? Cite IDs and flag unchecked links.”

1. Call `list_projects` to discover mounted filenames.
2. Call `search_elements` with `{"path":"intelligence.yaml","query":"briefing-service","kind":"ApplicationService"}`.
3. Call `get_element` with `{"path":"intelligence.yaml","id":"briefing-service"}` to find the owner and view IDs.
4. Call `get_neighbors` with the same arguments. Follow `briefing-service-serving-disseminate` using `get_relationship` to see why the target consumes the service.

The sample's `briefing-service` service belongs to `exercise-team`. It serves `disseminate` and appears in `services` and `platform`. An agent can trace further by passing each neighbor's ID back to `get_neighbors`.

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
| `archyaml://workspace/projects` | `list_projects` |
| `archyaml://catalog/types` | `list_types` |
| `archyaml://workspace/intelligence.yaml` | `export_json` |
| `archyaml://workspace/intelligence.yaml/views/overview` | `resolve_view` |
| `archyaml://workspace/intelligence.yaml/elements/briefing-service` | `get_element` |
| `archyaml://catalog/archimate/3.2/Serving` | `describe_kind` |

## Data access and errors

Only mounted projects are visible to agents. Browser uploads are temporary and unavailable through MCP. The service has no tools to modify files, execute commands or fetch URLs. Use a dedicated read-only model directory. Anyone with access can read included metadata and properties.

The API accepts top-level regular YAML files and their immediate element directories. It opens files relative to the workspace without following symlinks. Each snapshot is limited to 1,000 files, 8 MiB of YAML and 64 nesting levels. The Docker API runs on Linux.

Missing resources and invalid models produce tool errors with `isError` and a structured `code` and `message`. The `validate` tool returns diagnostics for invalid content. Protocol, argument and resource-read failures use the SDK's error handling. Tool outputs are available as structured content and JSON text.
