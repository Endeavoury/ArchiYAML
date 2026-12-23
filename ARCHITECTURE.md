# ArchiYAML architecture

A project describes a graph of elements and relationships. Each view chooses a subset to display. The CLI, web viewer and agent tools share the Python loader and validation rules. Project files provide persistence. The service needs no model database.

## From YAML to a diagram

```mermaid
flowchart LR
  M[Project manifest] --> L[Python loader]
  E[Element files] --> L
  L --> V[Validate model]
  C[Catalog, schemas and rules] --> V
  V --> Q[Query or resolve a view]
  Q --> J[JSON export]
  Q --> R[REST response]
  Q --> T[MCP tools]
  J --> W[Angular viewer]
  R --> W
  W --> S[SVG diagram]
```

For example, the [orders manifest](tests/fixtures/orders.yaml) references `tracking.yaml` in a view and `tracking` in a relationship. The [loader](src/backend/archiyaml/project.py) checks the filename against the ID and expands the project. The [validator](src/backend/archiyaml/validation.py) checks the graph. The [renderer](src/frontend/web/diagram.js) lays out the selected nodes and edges.

## Deployment paths

```mermaid
flowchart TB
  Browser -->|Local viewer| Web[Caddy on port 8080]
  Web -->|/api| Rest[Flask REST]
  Agent -->|/mcp| MCP[Read-only MCP]
  subgraph API[API container on port 8000]
    Rest --> Reader[Workspace reader]
    MCP --> Reader
    Rest -->|POST /api/open| Upload[In-memory project]
  end
  Reader --> Mount[(Read-only model directory)]
  Browser -->|Published demo| Pages[Static site]
  Pages --> Snapshot[Exported model.json]
```

- **Local viewer** — Caddy serves the compiled client and forwards REST requests. [ASGI setup](src/backend/api/asgi.py) hosts REST and MCP on the API port. Each workspace query reads a fresh snapshot.
- **Upload** — The browser sends the selected files in one request. The server resolves references within that request. Uploads do not change the workspace or become MCP projects.
- **Static viewer** — The [Pages builder](src/frontend/pages.js) exports the model during the build. The browser loads JSON directly. Changes to source YAML require a rebuild.

## Where to make a change

| Change | Start here | Verify with |
| --- | --- | --- |
| New vocabulary or rule | [Contract](src/contract) and [evidence](docs/sources.md) | [Generation and validation](docs/CONTRIBUTING.md#update-the-yaml-contract) |
| Project lookup or upload | [Workspace](src/backend/api/workspace.py) | [API tests](tests/test_api.py) and [MCP tests](tests/test_mcp.py) |
| Selection or links | [Viewer](src/frontend/web/main.ts) and [link handling](src/frontend/web/links.js) | [Viewer tests](src/frontend/test/diagram.test.js) |
| Public deployment | [Pages workflow](.github/workflows/pages.yml) | [Release procedure](docs/releases.md#publish-the-pages-demos) |

See the [decision log](docs/architecture-decisions.md), [trust boundaries](docs/security-architecture.md) and [configuration guide](docs/configuration.md).
