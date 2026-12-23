# Security architecture

The main assets are project YAML, exported model data and release packages. The deployment owner decides who can reach the services and which models they can read. See the [security policy](../SECURITY.md) for release checks and private reporting.

## Data boundaries

```mermaid
flowchart LR
  subgraph Clients
    Browser[Browser]
    Agent[MCP client]
  end
  subgraph Server[Trusted deployment]
    API[REST API]
    MCP[MCP server]
    Files[Workspace reader]
    Request[Request file map]
  end
  Browser -->|Open YAML| API
  API -->|Upload| Request
  API -->|Mounted project| Files
  Agent --> MCP
  MCP --> Files
  Files --> Models[(Read-only mount)]
```

## Controls and remaining risks

| Boundary | Implemented control | Operator action |
| --- | --- | --- |
| Network to service | [Compose](../compose.yaml) publishes both ports on loopback. MCP validates allowed hosts and origins. | Keep access restricted. Host and origin checks do not authenticate users. |
| Server to workspace | The [reader](../src/backend/api/workspace.py) limits directory depth, rejects symlinks and reads regular files. | Mount a dedicated read-only directory. Everyone with service access can inspect its models. |
| Upload to API | The [handler](../src/backend/api/server.py) limits requests to 8 MiB and 1,000 YAML files. References resolve in memory. | Select only the intended project folder. Even temporary uploads transmit file contents to the server. |
| YAML to model | [Parsing](../src/backend/archiyaml/io.py) rejects aliases, explicit tags and duplicate keys. The API also limits nesting. | Review untrusted text and external links. Schema checks cannot establish whether a claim is true. |
| Export to static site | The browser reads the full JSON snapshot without server-side filtering. | Inspect properties, annotations, links and off-diagram records before publishing. |
| Agent to model | The [MCP interface](mcp.md) exposes read-only tools. | Treat retrieved descriptions as data. Keep agent permissions separate from model content. |

## Verify a deployment

Check the effective mounts and host ports with `docker compose config`. Confirm that `/api/projects` lists only intended files. Open a synthetic project in the browser, then check the listing again. The upload should appear only in the requesting viewer. The [API tests](../tests/test_api.py) exercise isolation and malformed inputs.

If sensitive data becomes public, restrict access, review copies and exports, and use the [private reporting channel](../SECURITY.md#report-a-vulnerability) for software defects.

## Optional workspace boundaries

The database is an additional readable project when `ARCHIYAML_DB` is configured. Keep it outside public web directories. Only enable record and layout writes on a trusted network. Use private per-editor tokens in `ARCHIYAML_EDITORS` or a shared `ARCHIYAML_EDIT_TOKEN`. Shared tokens do not authenticate individual authors. Restrict filesystem access to the database and backups. The separate stdio editor inherits local filesystem privileges and should run only for trusted clients with per-write approval.

Chat is disabled by default. Enabling it allows connected readers to submit questions and a limited view context to the configured model on the API host. Verify model provenance, retention and resource limits before use. AI output is untrusted text. The AWS CLI integration uses the operator's active profile and region. Prefer an offline inventory when testing.
