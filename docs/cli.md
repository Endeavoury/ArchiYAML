# ArchiYAML terminal guide

Start a project from a sample, explore it in the terminal and run commands to edit, validate and inspect its architecture.

Try the [CLI examples](https://archiyaml.com/cli/) or browse the [command reference](commands.md) for all commands. Install the [CLI](installation.md#install-the-cli) and start in a fresh directory. The following example creates an order service, a business process and a view connecting them.

```sh
archiyaml scaffold service orders
cd orders
archiyaml
archiyaml ui
```

In the full-screen interface, use the arrows or `j` and `k` to navigate. Press Tab for relationships and views, `/` to search, `a` to create, `e` to edit YAML, `d` to delete, `u` to undo or `q` to quit. The interface requires a terminal with Python curses support.

## Draft a model in chat

Start with a new conversation. The first run guides you through provider and model selection.

```sh
archiyaml chat
```

Ask for an order tracking service that supports order fulfillment. Type `/show` to inspect the proposed YAML. Use `/save orders` to create a project, then `/quit` to return to the terminal.

```sh
archiyaml validate orders/architecture.yaml --strict
```

In 2.7.1, run `archiyaml chat setup` to change your default. Type `/model` inside a session to try another model with the same draft. The [chat guide](chat.md) covers provider keys, model search and undo.

## Scan a codebase

Run `archiyaml scan` from your source directory. Open the **Application Structure Viewpoint** in the generated project to see what the applications do, which data they handle and which services a UI calls. This is the default starting in 2.6.1. See the [project scanner](scanner.md) for a runnable example and diagram.

### Example

```sh
archiyaml scan . --dry-run
archiyaml scan
archiyaml validate --strict
archiyaml diagram --viewpoint application
archiyaml explore
```

The scanner writes `architecture.yaml` and `elements/` directly in the scanned project root. For example, `archiyaml scan ../my-repo` creates `../my-repo/architecture.yaml`. If either output already exists, the scan stops to protect your edits. Use `archiyaml scan ../my-repo -o my-model` to write a separate copy in a new directory. Use `--dry-run` for validated JSON without writing files.

Suppose a storefront calls `GET /api/orders/42` and an orders controller declares `GET /api/orders/{id}` returning `OrderDto`. The scanner can infer these relationships.

| Source | Relationship | Target |
| --- | --- | --- |
| Orders component | Composition | Orders HTTP API interface |
| Orders component | Assignment | Retrieve orders function |
| Orders HTTP API interface | Assignment | Orders service |
| Retrieve orders function | Realization | Orders service |
| Retrieve orders function | Access | OrderDto data object |
| Orders service | Serving | Storefront component |

Serving points from the provider to its consumer. The scanner compares HTTP methods and path patterns across projects. It skips ambiguous matches and removes query strings. Host names are ignored, so review matched routes when a client uses third-party APIs. A route-derived data object is an estimate when a response type is unclear. Inspect the descriptions for route examples.

### What the views show

- **Application** (`application`) uses the Application Structure viewpoint. It groups API routes by resource, identifies UI entry points and summarizes background jobs. A worker hosted with an API appears as a separate component within it. A recognized message type can appear as a data object accessed by the worker function.
- **Technology** (`technology`) shows platforms, functions and services for the selected projects.
- **Overview** (`overview`) connects these technology services to the application components they support.

The default scan omits packages. For the original dependency inventory, use `archiyaml scan --packages` or `archiyaml scan --local-only` for local project references only.

### Detection and limits

| Project | Examples of evidence |
| --- | --- |
| .NET | Project files, ASP.NET controller attributes, minimal API routes, background services and consumers |
| Java | Maven or Gradle projects, Spring request mappings, listeners and scheduled methods |
| Python | Python manifests, Flask and FastAPI decorators, Celery tasks |
| Go | Go modules, HTTP handlers, worker functions |
| Node.js | Package manifests, Express-style routes, queue handlers |
| React | React dependencies, JSX or TSX, fetch and Axios calls |
| Angular | Angular workspace or package declarations and HttpClient calls |

The scanner works offline and never executes application code. It uses static patterns and cannot confirm runtime traffic, infer every custom framework or resolve arbitrary URL expressions. It skips symlinks, common build folders and dependencies. Source analysis ignores common test and generated files, non-UTF-8 files and files over 2 MB. Without manifests it estimates projects by language.

The scanner favors projects with observable behavior and falls back to project components when none is detected. It details up to eight projects, prioritizing connected systems and a mix of roles. It summarizes additional active projects in one component. Each API or worker boundary has at most three responsibility groups, with fewer groups in larger workspaces. Scan a subdirectory to see more detail. Review names, paths and inferred relationships before sharing a model.

## Inspect and query

The default model is `architecture.yaml` in the current directory. Use `--file path/to/model.yaml` with the workbench commands below to override it. The original positional paths still work for `list`, `add`, `edit`, `delete`, `validate`, `export`, `view` and `impact`. Short forms include `ls`, `rm`, `obj` and `rel`.

```sh
archiyaml ls obj --group application
archiyaml list object --kind ApplicationService --format csv
archiyaml list relation --source tracking --target fulfill
archiyaml get object tracking
archiyaml describe object tracking
archiyaml describe Serving
archiyaml search tracking --format tree
archiyaml neighbors tracking
archiyaml tree tracking --depth 3
archiyaml path tracking fulfill
archiyaml dependencies fulfill
archiyaml impact tracking --target fulfill
```

Use `--format table|yaml|json|csv|tree` for lists, searches, neighbors and individual records. `--unused` selects records outside all views. `orphans` finds objects without relationships. Tree and path queries follow links in either direction by default. Dependencies follow incoming links. Use `--direction downstream` for outgoing links. Graph queries are bounded by `--limit` and `--depth`. A tree shows the first shortest route to each reachable record.

## Edit records and views

Run `archiyaml add object` or `archiyaml add relation` in a terminal to start the wizard. For scripts, supply an ID, kind and any required endpoints. See [field updates and editor controls](getting-started.md#edit-yaml-from-the-cli). Add `--dry-run` to preview a record or view change.

```sh
archiyaml clone object tracking alerts
archiyaml edit object alerts --title "Order alerts"
archiyaml set alerts owner Operations
archiyaml set alerts properties.sla 99.99 --json-value
archiyaml tag alerts critical
archiyaml label alerts domain=orders
archiyaml list object --owner Operations
archiyaml unset alerts properties.sla
archiyaml add rel notifies --kind Serving --source alerts --target fulfill
archiyaml rename object alerts notifications
archiyaml add view updates --objects notifications fulfill
archiyaml view updates layout --direction LR
archiyaml view updates add object tracking
archiyaml view updates add relation supports
archiyaml view updates preview
archiyaml view updates remove relation supports
archiyaml edit view updates --title "Order updates"
archiyaml list view
archiyaml validate --strict
```

Renaming updates element filenames, relationship endpoints, view references and decision references. Cloning copies the record only. `move` enforces catalog groups. To reclassify an object across layers, supply a compatible kind, for example `archiyaml move object notifications --group business --kind BusinessService --dry-run`. Validation also checks existing relationships.

A generated view includes links whose endpoints are both selected. Add nodes before their links and remove links before their endpoints. Use `archiyaml delete view updates` to remove just the view. Deleting a referenced record requires `--cascade` to remove dependent relationships and view entries. Decision references still require explicit review.

## Quality and history

```sh
archiyaml doctor
archiyaml stats --json
archiyaml duplicates
archiyaml orphans
archiyaml lint
archiyaml validate --fix
```

The doctor reports missing owners, descriptions, disconnected objects, repeated titles within a kind and unchecked rules. Lint exits with status 1 when findings remain. Coverage measures the percentage of elements present in at least one view. Automatic repair only collapses identical repeated view entries. It leaves conflicting layouts for review.

```sh
archiyaml snapshot create before-review
archiyaml edit object tracking --title "Shipping status"
archiyaml diff
archiyaml history
archiyaml undo
archiyaml redo
archiyaml snapshot restore before-review
```

History records YAML mutations made by this CLI. Plain `diff` compares the latest applied edit with the current model. Use `diff before.yaml after.yaml` for two files. Undo and redo check affected files for external changes. A new edit clears the redo branch. `snapshot list` shows named copies. Restoring replaces the project's YAML with the saved copy, including removing elements created since the snapshot. The restore itself can be undone.

History and snapshots contain model data. Keep the per-project SQLite files under `$XDG_STATE_HOME/archiyaml` (default `~/.local/state/archiyaml`) private. State is keyed by the absolute manifest path. Keep Git backups for long-term history.

## Contexts and preferences

```sh
archiyaml context add orders architecture.yaml
archiyaml context list
archiyaml context use orders
archiyaml context clear
archiyaml config set editor vi
archiyaml config set theme dark
archiyaml config set default-file architecture.yaml
archiyaml config list
```

Explicit paths take priority over the active context, then the configured default. A context stores an absolute path. Clear it to work relative to the current directory. Choose `auto`, `light`, `dark` or `plain` for the theme. Editor settings accept an executable and arguments. These settings live in `$XDG_CONFIG_HOME/archiyaml/config.json` (default `~/.config/archiyaml/config.json`).

Enable completion for the current Bash session with `eval "$(archiyaml completion bash)"`. For Zsh use `eval "$(archiyaml completion zsh)"` after initializing completion. For Fish use `archiyaml completion fish | source`.

## Local browser preview

```sh
archiyaml watch --browser --view services
```

The wheel includes the viewer assets. The preview binds to `127.0.0.1:8081`, serves the selected model and reloads the page when project YAML changes. Choose another port with `--port`. Use `serve` for a static session or `open --view services` to start the server and open the browser without live reload. Stop each session with Ctrl+C. The preview exposes the selected model to local clients. Use Docker Compose for the REST API, uploads and MCP.

## Project tools and architecture intelligence

In a fresh directory, run `archiyaml wizard` for guided setup or choose a starter. Each starter includes three views. The enterprise template traces lending to a risk goal. The microservices template follows orders across billing, inventory and shipping. The cloud templates add identity and storage services, while the Kubernetes template models ingress and the node runtime. They describe examples, never provision infrastructure.

```sh
archiyaml templates list
archiyaml init --template kubernetes
archiyaml search componet --fuzzy
archiyaml explain component
archiyaml cycles --format json
archiyaml bulk edit runtime component --field owner --value Platform --dry-run
archiyaml bulk edit runtime component --field owner --value Platform
archiyaml format --dry-run
archiyaml watch --validate --strict
```

Choose `microservices`, `aws`, `azure`, `enterprise` or `kubernetes`. Use `--file PATH` on analysis and maintenance commands. Stop the watcher with Ctrl+C. Plain `watch` still serves the browser preview. In `archiyaml explore`, Enter follows a connection, `b` returns and `y` displays highlighted YAML. Run `archiyaml bulk edit` without arguments for interactive field selection.

`cycles` groups mutually reachable records, excluding undirected associations. It also reports records whose removal would split a connected component. These are candidates for review, not proof of an outage.

On a copy of an older project, use `archiyaml migrate --dry-run` then `archiyaml migrate` to update resource versions, kind references and decision keys. `upgrade` is an alias for project migration. Use version control to roll back to the old namespace. `format` normalizes YAML while preserving comments. `lint --fix` removes identical duplicate view entries and returns a failing status if other quality findings remain.
