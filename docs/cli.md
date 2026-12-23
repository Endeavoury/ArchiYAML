# ArchiYAML terminal guide

Install the [CLI](installation.md#install-the-cli) and start in a fresh directory. The following example creates an order service, a business process and a view connecting them.

```sh
archyaml scaffold service orders
cd orders
archyaml
archyaml ui
```

In the full-screen interface, use the arrows or `j` and `k` to navigate. Press Tab for relationships and views, `/` to search, `a` to create, `e` to edit YAML, `d` to delete, `u` to undo or `q` to quit. The interface requires a terminal with Python curses support.

## Inspect and query

The default model is `architecture.yaml` in the current directory. Use `--file path/to/model.yaml` with the workbench commands below to override it. The original positional paths still work for `list`, `add`, `edit`, `delete`, `validate`, `export`, `view` and `impact`. Short forms include `ls`, `rm`, `obj` and `rel`.

```sh
archyaml ls obj --group application
archyaml list object --kind ApplicationService --format csv
archyaml list relation --source tracking --target fulfill
archyaml get object tracking
archyaml describe object tracking
archyaml describe Serving
archyaml search tracking --format tree
archyaml neighbors tracking
archyaml tree tracking --depth 3
archyaml path tracking fulfill
archyaml dependencies fulfill
archyaml impact tracking --target fulfill
```

Use `--format table|yaml|json|csv|tree` for lists, searches, neighbors and individual records. `--unused` selects records outside all views. `orphans` finds objects without relationships. Tree and path queries follow links in either direction by default. Dependencies follow incoming links. Use `--direction downstream` for outgoing links. Graph queries are bounded by `--limit` and `--depth`. A tree shows the first shortest route to each reachable record.

## Edit records and views

Run `archyaml add object` or `archyaml add relation` in a terminal to start the wizard. For scripts, supply an ID, kind and any required endpoints. See [field updates and editor controls](getting-started.md#edit-yaml-from-the-cli). Add `--dry-run` to preview a record or view change.

```sh
archyaml clone object tracking alerts
archyaml edit object alerts --title "Order alerts"
archyaml set alerts owner Operations
archyaml set alerts properties.sla 99.99 --json-value
archyaml tag alerts critical
archyaml label alerts domain=orders
archyaml list object --owner Operations
archyaml unset alerts properties.sla
archyaml add rel notifies --kind Serving --source alerts --target fulfill
archyaml rename object alerts notifications
archyaml add view updates --objects notifications fulfill
archyaml view updates layout --direction LR
archyaml view updates add object tracking
archyaml view updates add relation supports
archyaml view updates preview
archyaml view updates remove relation supports
archyaml edit view updates --title "Order updates"
archyaml list view
archyaml validate --strict
```

Renaming updates element filenames, relationship endpoints, view references and decision references. Cloning copies the record only. `move` enforces catalog groups. To reclassify an object across layers, supply a compatible kind, for example `archyaml move object notifications --group business --kind BusinessService --dry-run`. Validation also checks existing relationships.

A generated view includes links whose endpoints are both selected. Add nodes before their links and remove links before their endpoints. Use `archyaml delete view updates` to remove just the view. Deleting a referenced record requires `--cascade` to remove dependent relationships and view entries. Decision references still require explicit review.

## Quality and history

```sh
archyaml doctor
archyaml stats --json
archyaml duplicates
archyaml orphans
archyaml lint
archyaml validate --fix
```

The doctor reports missing owners, descriptions, disconnected objects, repeated titles within a kind and unchecked rules. Lint exits with status 1 when findings remain. Coverage measures the percentage of elements present in at least one view. Automatic repair only collapses identical repeated view entries. It leaves conflicting layouts for review.

```sh
archyaml snapshot create before-review
archyaml edit object tracking --title "Shipping status"
archyaml diff
archyaml history
archyaml undo
archyaml redo
archyaml snapshot restore before-review
```

History records YAML mutations made by this CLI. Plain `diff` compares the latest applied edit with the current model. Use `diff before.yaml after.yaml` for two files. Undo and redo check affected files for external changes. A new edit clears the redo branch. `snapshot list` shows named copies. Restoring replaces the project's YAML with the saved copy, including removing elements created since the snapshot. The restore itself can be undone.

History and snapshots contain model data. Keep the per-project SQLite files under `$XDG_STATE_HOME/archyaml` (default `~/.local/state/archyaml`) private. State is keyed by the absolute manifest path. Keep Git backups for long-term history.

## Contexts and preferences

```sh
archyaml context add orders architecture.yaml
archyaml context list
archyaml context use orders
archyaml context clear
archyaml config set editor vi
archyaml config set theme dark
archyaml config set default-file architecture.yaml
archyaml config list
```

Explicit paths take priority over the active context, then the configured default. A context stores an absolute path. Clear it to work relative to the current directory. Choose `auto`, `light`, `dark` or `plain` for the theme. Editor settings accept an executable and arguments. These settings live in `$XDG_CONFIG_HOME/archyaml/config.json` (default `~/.config/archyaml/config.json`).

Enable completion for the current Bash session with `eval "$(archyaml completion bash)"`. For Zsh use `eval "$(archyaml completion zsh)"` after initializing completion. For Fish use `archyaml completion fish | source`.

## Local browser preview

```sh
archyaml watch --browser --view services
```

The wheel includes the viewer assets. The preview binds to `127.0.0.1:8081`, serves the selected model and reloads the page when project YAML changes. Choose another port with `--port`. Use `serve` for a static session or `open --view services` to start the server and open the browser without live reload. Stop each session with Ctrl+C. The preview exposes the selected model to local clients. Use Docker Compose for the REST API, uploads and MCP.
