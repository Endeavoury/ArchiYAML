# Generate YAML in Claude Code or Codex and query it over MCP

If the tracking runtime goes offline, which business goal could be affected? Build a five-element model, serve it locally and follow the evidence across four architecture views. The authoring skill writes local files. The MCP connection reads the saved project.

## Prepare the workspace

Use Python 3.11 or newer and run commands from the repository root in Bash. The checkout includes both [client skills](../ai-integration.md). You can also run the entire example without an AI client.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install '.[api]'
```

## Generate the YAML

Choose one route per run. Start with a fresh `models/orders-demo` directory name. If it already exists, use a new name throughout or skip to validation.

**Claude Code** — run `claude` and paste this prompt.

```text
/archiyaml Create models/orders-demo from docs/demo/orders.yaml using the skill's create.py helper with --strict. Generate architecture.yaml and individual element YAML files. Preserve every ID and architecture label. Resolve all four views and show me the Serving relationship with its source and target.
```

**Codex** — run `codex` and paste this prompt.

```text
$archiyaml Create models/orders-demo from docs/demo/orders.yaml using the skill's create.py helper with --strict. Generate architecture.yaml and individual element YAML files. Preserve every ID and architecture label. Resolve all four views and show me the Serving relationship with its source and target.
```

**From plain language** — to design the same project without the input file, use this request instead of the prompt above. Start it with `/archiyaml` in Claude Code or `$archiyaml` in Codex.

```text
Create a new ArchiYAML project in models/orders-demo for Order tracking
(model ID order-demo). Generate architecture.yaml and one YAML file per
element. Use these four views, each showing one link and both endpoints.
Use the level as metadata.labels.architecture and the second word as the view ID.

system deployment — Node Tracking runtime (runtime) realizes ApplicationService
Order tracking (tracking) via hosts.
solution services — Order tracking serves BusinessProcess Fulfill order
(fulfill) via supports.
domain operations — Fulfill order realizes Capability Delivery management
(delivery) via implements.
enterprise outcomes — Delivery management realizes Goal Reliable deliveries
(reliable) via achieves.

Reuse the IDs across views. Omit unknown owners. Validate strictly and
resolve all four views. Report the generated paths and any diagnostics.
```

**Terminal replay** — run the same helper directly with the [compact input](orders.yaml).

```sh
python .agents/skills/archiyaml/scripts/create.py models/orders-demo --strict < docs/demo/orders.yaml
```

Check the output from any route. The manifest contains four relationships and four views. Each of the five elements has one file under `elements/`. The `services` and `deployment` views share `tracking.yaml`.

```sh
archiyaml validate models/orders-demo/architecture.yaml --strict
archiyaml view models/orders-demo/architecture.yaml services --json
cat models/orders-demo/elements/tracking.yaml
```

## Read the running layers

In the first terminal, start the API. Keep this unauthenticated demo on loopback. The server looks for manifests directly inside the configured directory.

```sh
ARCHIYAML_MODELS=./models/orders-demo python -m uvicorn api.asgi:app --app-dir src/backend --host 127.0.0.1 --port 8000
```

In a second terminal at the repository root, run the [MCP client](../../tools/demo_mcp.py).

```sh
source .venv/bin/activate
python tools/demo_mcp.py
```

For an existing server, pass its mounted filename and endpoint, for example `python tools/demo_mcp.py google.yaml --url http://127.0.0.1:8000/mcp`. The client calls `list_projects`, `validate`, `list_views` and `resolve_view`. It prints the links visible in each view. The replay produces the following output. Read from the bottom up. An assistant may order the views differently.

```text
architecture.yaml - Order tracking
enterprise / outcomes
  Delivery management (delivery) --Realization [achieves]--> Reliable deliveries (reliable)
domain / operations
  Fulfill order (fulfill) --Realization [implements]--> Delivery management (delivery)
solution / services
  Order tracking (tracking) --Serving [supports]--> Fulfill order (fulfill)
system / deployment
  Tracking runtime (runtime) --Realization [hosts]--> Order tracking (tracking)
```

## Ask the assistant for an impact assessment

If `archiyaml` is already configured for this endpoint, reuse it. Otherwise run the command for your client, then start a fresh session in the repository. See [MCP configuration](../mcp.md#connect) for other connection options.

```sh
# Claude Code
claude mcp add --transport http archiyaml http://127.0.0.1:8000/mcp

# Codex
codex mcp add archiyaml --url http://127.0.0.1:8000/mcp
```

Paste the matching prompt.

```text
/archiyaml-context Use only the running archiyaml MCP server. Find architecture.yaml and validate it. If Tracking runtime goes offline, which process and goal could be affected? Resolve all four views and verify the chain with get_neighbors. Cite view and relationship IDs, flag warnings and separate modeled dependencies from actual outage evidence.
```

```text
$archiyaml-context Use only the running archiyaml MCP server. Find architecture.yaml and validate it. If Tracking runtime goes offline, which process and goal could be affected? Resolve all four views and verify the chain with get_neighbors. Cite view and relationship IDs, flag warnings and separate modeled dependencies from actual outage evidence.
```

**Expected finding** — Fulfill order relies on Order tracking through `supports`. The process contributes to Reliable deliveries through Delivery management. The model shows potential impact. It contains no live health or failover data.

## Show a live change

In the authoring client, try a change in plain language. Prefix the following request with `/archiyaml` in Claude Code or `$archiyaml` in Codex.

> In models/orders-demo, rename Order tracking to Parcel tracking. Keep the tracking ID and filename. Validate strictly and resolve both affected views.

Run `python tools/demo_mcp.py` again. Both `services` and `deployment` should now show Parcel tracking with the original ID. No server restart is needed. Stop the API with Ctrl+C when finished.
