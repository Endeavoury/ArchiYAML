# Configure the viewer and API

Choose ports, model directories and runtime settings for the ArchiYAML viewer and API before starting your deployment.

## Docker Compose

[Compose](../compose.yaml) reads the following variables from the shell or a local `.env` file. Paths are relative to the Compose project directory.

| Variable | Default | Effect |
| --- | --- | --- |
| `ARCHIYAML_MODELS` | `./example/google` | Host directory mounted read-only at `/models` in the API container |
| `ARCHIYAML_PORT` | `8080` | Loopback port for the viewer and REST proxy |
| `ARCHIYAML_API_PORT` | `8000` | Loopback port for direct REST and MCP access |

For example, preview the test workspace on alternate ports. Review the resolved configuration before starting it.

```sh
export ARCHIYAML_MODELS=./tests/fixtures
export ARCHIYAML_PORT=18080
export ARCHIYAML_API_PORT=18000
docker compose config
docker compose up --build -d --wait
curl -fsS http://127.0.0.1:18080/api/projects
```

The listing should include `orders.yaml`. Use `http://127.0.0.1:18000/mcp` for MCP. Run `docker compose down` when done and unset the three variables before returning to defaults. The [two-example override](../compose.examples.yaml) replaces the model mount with explicit paths.

## Service settings

When running the API directly, `ARCHIYAML_MODELS` is a path inside the server environment and defaults to `/models`. The [MCP transport](../src/backend/api/asgi.py) accepts loopback hosts and an additional host and port from `ARCHIYAML_MCP_HOST`, defaulting to `api:8000`.

The [web proxy](../src/frontend/Caddyfile) reads `API_UPSTREAM` in the web container and defaults to `api:8000`. Changing a published host port does not change the internal service address.

## Helm

The [chart defaults](../charts/archiyaml/values.yaml) use one replica per component. Set `models.existingClaim` to an existing claim and optionally `models.subPath` to a directory within it. Without a claim the model directory is empty. Set `api.repository` and `web.repository` for a registry mirror and `imagePullSecrets` for authenticated pulls. See the [deployment example](releases.md#kubernetes-and-helm).
