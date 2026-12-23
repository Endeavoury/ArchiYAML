# ArchiYAML

Store each ArchiMate 3.2 element in a separate YAML file and reuse it by filename in any view. ArchiYAML validates definitions, exports JSON and renders interactive diagrams.

[Open the live viewer](https://endeavoury.github.io/ArchiYAML/) · [Intelligence Cycle example](examples/intelligence-cycle/README.md)

## Releases

The [release guide](docs/releases.md) covers versioned Docker images, Kubernetes installation with Helm, and the Codex and Claude Code skill packages. Push a matching stable version tag to publish. A manual workflow run builds the downloads without publishing.

## Docker viewer and API

```sh
docker compose up --build -d
```

The Angular frontend uses spartan-ng controls around the D3 and Dagre diagram. [Frontend development](docs/viewer.md) covers local builds and tests.

Open [the viewer](http://127.0.0.1:8080) and select **Open YAML** to load a project folder. Select a view in the sidebar. Select an element or a relationship to inspect it. [Viewer instructions](docs/viewer.md) cover read-only mounts, colors, layout and SVG export.

Docker starts with an empty `models/` directory. Mount any project with `ARCHIYAML_MODELS=/absolute/path/to/models docker compose up -d --wait`. To run the bundled example, set `ARCHIYAML_MODELS=./examples/intelligence-cycle` before the Compose command. The library, Docker images and default test suite work independently of the example.

The [web viewer](http://127.0.0.1:8080) and [JSON API](http://127.0.0.1:8000/api) run in separate containers. Only the API reads the YAML directory. To query the small order fixture, mount the test directory explicitly.

```sh
ARCHIYAML_MODELS=./tests/fixtures docker compose up -d --build --wait api
curl -fsS http://127.0.0.1:8000/api/projects
curl -fsS http://127.0.0.1:8000/api/projects/orders.yaml/elements/tracking
curl -fsS http://127.0.0.1:8000/api/projects/orders.yaml/views/overview
```

See the [API reference](docs/api.md) for relationships, neighbors, filters, kind definitions and uploads. Stop both services with `docker compose down`.

## Give an agent architecture context

Connect an MCP client to the API's Streamable HTTP endpoint at `http://127.0.0.1:8000/mcp`. The [MCP guide](docs/mcp.md) includes client configuration, 11 read-only tools, resource URIs and access limits.

Try asking “In orders.yaml, which business processes use Order tracking? Include the relationship IDs and views.”

```sh
ARCHIYAML_MODELS=./tests/fixtures docker compose up --build -d --wait api
docker compose exec -T api python - < tools/check_mcp.py
```

## Create diagrams from a prompt

Follow the [quick start](#quick-start) to install ArchiYAML. Launch Codex or Claude Code from this checkout with the virtual environment active. Both discover the same [project skill](.agents/skills/archiyaml/SKILL.md). MCP is optional.

In Codex, try this prompt.

```text
$archiyaml Create models/orders. The Order tracking application service supports the Fulfill order business process. Show both in an overview. Validate strictly.
```

In Claude Code, use the same prompt with `/archiyaml`, or extend the result.

```text
/archiyaml Add a service inventory view to models/orders/architecture.yaml. Reuse Order tracking and keep the overview intact.
```

The agent interprets the prompt and writes local files. The creation helper accepts an architecture/v1 model on stdin and refuses existing output directories. Open `models/orders` in the viewer or check the result locally.

```sh
archiyaml validate models/orders/architecture.yaml --strict
archiyaml view models/orders/architecture.yaml overview --json
```

## Quick start

From the repository root with Python 3.11 or newer, create a virtual environment and install the CLI.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install .
```

For a first diagram, copy the [orders.yaml](tests/fixtures/orders.yaml) example and its elements, change the display names and resolve the overview. The output contains the concepts and presentation settings for this view.

```sh
mkdir first
cp -r tests/fixtures/orders-elements first/
cp -n tests/fixtures/orders.yaml first/architecture.yaml
archiyaml validate first/architecture.yaml --strict
archiyaml view first/architecture.yaml overview --json > first.json
```

### Build from templates

Run these commands in a new project directory. The CLI creates a project and two separate element files. The [resource guide](docs/resources.md) explains the structure and compares it with Kubernetes and Backstage.

```sh
archiyaml init my-model.yaml
archiyaml template BusinessProcess --name fulfill --title "Fulfill order" --output elements/fulfill.yaml
archiyaml template ApplicationService --name tracking --title "Order tracking" --owner order-platform --lifecycle pilot --output elements/tracking.yaml
```

See [the service file](tests/fixtures/enterprise-elements/tracking.yaml) for tags, ownership and output. Replace sample data with your own values. Keep `metadata.name` equal to the filename without `.yaml`. Change `metadata.title` to rename the element on a diagram.

Use the following content for `my-model.yaml`. The two views share `tracking.yaml`. The Serving relationship references the stable IDs.

```yaml
apiVersion: archiyaml/v1
kind: Architecture
metadata:
  name: orders
  title: Order fulfillment
  labels: {domain: logistics}
spec:
  archimate: '3.2'
  owner: order-platform
  elements: elements
  relationships:
    - apiVersion: archiyaml/v1
      kind: Serving
      metadata:
        name: supports
      spec:
        source: tracking
        target: fulfill
  views:
    - apiVersion: archiyaml/v1
      kind: View
      metadata:
        name: overview
        title: Business support
      spec:
        direction: TB
        nodes: [fulfill.yaml, tracking.yaml]
        edges: [{ref: supports}]
    - apiVersion: archiyaml/v1
      kind: View
      metadata:
        name: services
        title: Service inventory
      spec:
        nodes: [tracking.yaml]
        edges: []
```

```sh
archiyaml validate my-model.yaml --strict
archiyaml export my-model.yaml --json > my-model.json
archiyaml view my-model.yaml services --json
```

### Check a complete project

```sh
archiyaml validate tests/fixtures/orders.yaml --strict
archiyaml export tests/fixtures/orders.yaml --json
archiyaml view tests/fixtures/orders.yaml overview --json
```

Compare [model JSON](tests/fixtures/orders.json) with [resolved view JSON](tests/fixtures/overview.json).

## Look up what a kind means

The [kind index](kinds.json) gives software a definition, modeling question, example, comparison and source page for each ArchiMate kind. Look up a single kind or send a model with its vocabulary to another tool.

```sh
archiyaml describe ApplicationService
archiyaml describe archiyaml://catalog/archimate/3.2/Serving
archiyaml export tests/fixtures/orders.yaml --with-context > orders-context.json
archiyaml view tests/fixtures/orders.yaml overview --with-context > overview-context.json
```

With `--with-context`, read the original JSON from `data` and look up each record's `type` in `kinds`. A view includes only the kinds it uses. See the [integration guide](docs/interfaces.md#kind-context) for field meanings.

## Element files and view loading

The `spec.elements` field (`elements` in compact files) names a directory beside the project file. Each element or junction lives directly inside it as `<id>.yaml`. For example, [orders.yaml](tests/fixtures/orders.yaml) names `orders-elements` and loads [fulfill.yaml](tests/fixtures/orders-elements/fulfill.yaml) and [tracking.yaml](tests/fixtures/orders-elements/tracking.yaml). Use plain filenames, without paths or symlinks. Change the display name in one file to update every view.

For custom presentation, replace a filename in `nodes` with a mapping such as `{file: tracking.yaml, style: {fill: '#bde'}}`. See [explicit bounds](tests/fixtures/enterprise.yaml) for an example.

The `view` command checks the project structure, then reads only the element files named by that view. It checks the selected edges and their visible endpoints. Run `validate` before committing. It checks every `.yaml` file in the element directory, all relationships and all views, including global IDs and junction degree. `export` also loads the complete project.

## Contract and assumptions

- Use UTF-8 YAML with unique string keys. Quote dates, numeric-looking strings and YAML booleans such as `'on'`. PyYAML resolves plain scalars before validation. Aliases, explicit tags, duplicate keys and non-JSON values are rejected.
- Keep IDs unique across model, elements, junctions, relationships and views. Use `^[a-z][a-z0-9._-]*$`. Rename by editing `metadata.title` (`name` in compact files). Supply nonblank names except on relationships and junctions, where they are optional.
- Model, elements, relationships and views accept optional `metadata.description` text and a `spec.properties` object containing JSON values. Keep presentation in views. See the [type reference](docs/reference.md) for all 73 snippets, directions and relationship attributes.
- Each view requires `nodes` and `edges` arrays. Include each reference once per view. Show both endpoints for every displayed edge. Supply optional `viewpoint` text, `direction` (`TB`, `BT`, `LR`, `RL`) and JSON object `style` on views, with optional style overrides on nodes and edges.
- Omit coordinates for automatic layout in the viewer. Node `bounds` contain numeric `x`, `y`, positive `width` and `height`. Edge `bendpoints` are ordered `{x, y}` pairs. Coordinates use logical units with the origin at top left.
- For editor completion, add `# yaml-language-server: $schema=./project.schema.json` atop a root project and `# yaml-language-server: $schema=../element.schema.json` atop an element file. Adjust the relative path for other directories. Reference checks and legality checks run in the CLI.

## Troubleshooting

If you remove `fulfill` from the overview while keeping the Serving edge, validation reports the missing target.

```text
errors tests/fixtures/orders.yaml: $.views[0].edges[0] (id=overview): Show target fulfill or hide supports
```

Restore `fulfill.yaml` in that view's nodes or remove the edge from its edges. The underlying relationship can stay.

Errors return nonzero. JSON goes to stdout and diagnostics to stderr. Unknown triples produce `unchecked` warnings. Pass `--strict` to validate, export or view to make these fatal. Verified denials always fail. Read the [coverage limits](docs/sources.md) before relying on strict mode.

## Version migration

New projects use `apiVersion: archiyaml/v1` with `kind: Architecture` and `spec.archimate: '3.2'`. Compact `architecture/v2` projects and self-contained `architecture/v1` models remain readable. JSON exports use the self-contained model format. See the [field mapping](docs/resources.md) to migrate one file at a time.

To migrate v1, move each item in `elements` into `elements/<id>.yaml` as a single mapping without the list dash. Set `elements: elements` and `format: architecture/v2`. Replace node entries like `{ref: tracking}` with `tracking.yaml`. For styled nodes replace `ref: tracking` with `file: tracking.yaml` and keep other fields. Preserve relationship IDs, endpoints and edge references. Validate the migrated project and compare its resolved views with the originals.

## Development

```sh
python -m pip install -e '.[test]'
PYTHONPATH=src python tools/generate.py
python -m pytest -q
ruff check src tools tests
ruff format --check src tools tests
```

Edit `catalog.yaml` for vocabulary changes. Regenerate the schemas, templates, reference and sample exports. Commit generated changes together. The generator validates the registry against [its schema](catalog.schema.json). Tests in `tests/test_*.py` check every snippet in a model and compare regenerated files byte for byte. Run `python tools/verify_rules.py` separately with network access to audit the pinned relationship data.

The library lives in [src/archiyaml](src/archiyaml) with the entry point in `cli.py`. See [library, renderer and MCP contracts](docs/interfaces.md).

See [release verification](docs/verification.md) for wheel testing and CLI comparisons in an isolated directory.
