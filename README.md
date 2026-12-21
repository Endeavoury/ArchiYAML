# ArchiYAML

Store each ArchiMate 3.2 element in a separate YAML file and reuse it by filename in any view. Archiyaml validates definitions and exports JSON. This release has no graphics engine, MCP server, web UI or database.

## Quick start

From the repository root with Python 3.11 or newer, create a virtual environment and install the CLI.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install .
```

For a first diagram, copy the compact [orders.yaml](examples/orders.yaml) example and its elements, change the display names and resolve the overview. The output contains everything a future renderer needs to select the concepts.

```sh
cp -r examples/orders-elements .
cp -n examples/orders.yaml first.yaml
archyaml validate first.yaml --strict
archyaml view first.yaml overview --json > first.json
```

### Build from templates

Run these commands in a new project directory. The CLI creates a project and two separate element files. The [resource guide](docs/resources.md) explains the structure and compares it with Kubernetes and Backstage.

```sh
archyaml init my-model.yaml
archyaml template BusinessProcess --name fulfill --title "Fulfill order" --output elements/fulfill.yaml
archyaml template ApplicationService --name tracking --title "Order tracking" --owner order-platform --lifecycle pilot --output elements/tracking.yaml
```

Open [the service example](examples/enterprise-elements/tracking.yaml) to see labels, annotations, tags, links and service objectives. Replace sample data with your own values. Keep `metadata.name` equal to the filename without `.yaml`. Change `metadata.title` to rename the element on a diagram.

Use the following content for `my-model.yaml`. The two views share `tracking.yaml`. The Serving relationship references the stable IDs.

```yaml
apiVersion: archyaml/v1
kind: Architecture
metadata:
  name: orders
  title: Order fulfillment
  labels: {domain: logistics}
spec:
  archimate: '3.2'
  owner: fulfillment-operations
  elements: elements
  relationships:
    - apiVersion: archyaml/v1
      kind: Serving
      metadata:
        name: supports
      spec:
        source: tracking
        target: fulfill
  views:
    - apiVersion: archyaml/v1
      kind: View
      metadata:
        name: overview
        title: Business support
      spec:
        direction: TB
        nodes: [fulfill.yaml, tracking.yaml]
        edges: [{ref: supports}]
    - apiVersion: archyaml/v1
      kind: View
      metadata:
        name: services
        title: Service inventory
      spec:
        nodes: [tracking.yaml]
        edges: []
```

```sh
archyaml validate my-model.yaml --strict
archyaml export my-model.yaml --json > my-model.json
archyaml view my-model.yaml services --json
```

### Run the supplied examples

```sh
archyaml validate examples/orders.yaml
archyaml validate examples/orders.yaml --strict
archyaml export examples/orders.yaml --json
archyaml view examples/orders.yaml overview --json
archyaml validate examples/enterprise.yaml --strict
archyaml validate examples/relationships.yaml --strict
```

Compare [model JSON](examples/orders.json) with [resolved view JSON](examples/overview.json). [Enterprise](examples/enterprise.yaml) follows delivery goals through a pilot deployment. [Relationships](examples/relationships.yaml) demonstrates all 11 types.

## Look up what a kind means

The [kind index](kinds.json) gives software a definition, modeling question, example, comparison and source page for each ArchiMate kind. Look up a single kind or send a model with its vocabulary to another tool.

```sh
archyaml describe ApplicationService
archyaml describe archyaml://catalog/archimate/3.2/Serving
archyaml export examples/orders.yaml --with-context > orders-context.json
archyaml view examples/enterprise.yaml outcomes --with-context > outcomes-context.json
```

With `--with-context`, read the original JSON from `data` and look up each record's `type` in `kinds`. A view includes only the kinds it uses. See the [integration guide](docs/interfaces.md#kind-context) for field meanings.

## Element files and view loading

The `spec.elements` field (`elements` in compact files) names a directory beside the project file. Each element or junction lives directly inside it as `<id>.yaml`. For example, [orders.yaml](examples/orders.yaml) names `orders-elements` and loads [fulfill.yaml](examples/orders-elements/fulfill.yaml) and [tracking.yaml](examples/orders-elements/tracking.yaml). Use plain filenames, without paths or symlinks. Change the display name in one file to update every view.

For custom presentation, replace a filename in `nodes` with a mapping such as `{file: tracking.yaml, style: {fill: '#bde'}}`. The [enterprise example](examples/enterprise.yaml) also sets bounds.

The `view` command checks the project structure, then reads only the element files named by that view. It checks the selected edges and their visible endpoints. Run `validate` before committing. It checks every `.yaml` file in the element directory, all relationships and all views, including global IDs and junction degree. `export` also loads the complete project.

## Contract and assumptions

- Use UTF-8 YAML with unique string keys. Quote dates, numeric-looking strings and YAML booleans such as `'on'`. PyYAML resolves plain scalars before validation. Aliases, explicit tags, duplicate keys and non-JSON values are rejected.
- Keep IDs unique across model, elements, junctions, relationships and views. Use `^[a-z][a-z0-9._-]*$`. Rename by editing `metadata.title` (`name` in compact files). Supply nonblank names except on relationships and junctions, where they are optional.
- Model, elements, relationships and views accept optional `metadata.description` text and a `spec.properties` object containing JSON values. Keep presentation in views. See the [type reference](docs/reference.md) for all 73 snippets, directions and relationship attributes.
- Each view requires `nodes` and `edges` arrays. Include each reference once per view. Show both endpoints for every displayed edge. Supply optional `viewpoint` text, `direction` (`TB`, `BT`, `LR`, `RL`) and JSON object `style` on views, with optional style overrides on nodes and edges.
- Omit coordinates for automatic layout by a future renderer. Node `bounds` contain numeric `x`, `y`, positive `width` and `height`. Edge `bendpoints` are ordered `{x, y}` pairs. Coordinates use logical units with the origin at top left.
- For editor completion, add `# yaml-language-server: $schema=./project.schema.json` atop a root project and `# yaml-language-server: $schema=../element.schema.json` atop an element file. Adjust the relative path for other directories. Reference checks and legality checks run in the CLI.

## Troubleshooting

If you remove `fulfill` from the orders overview while keeping `supports`, validation reports the missing target.

```text
errors examples/orders.yaml: $.views[0].edges[0] (id=overview): Show target fulfill or hide supports
```

Restore `fulfill.yaml` in that view's nodes or remove the edge from its edges. The underlying relationship can stay.

Errors return nonzero. JSON goes to stdout and diagnostics to stderr. Unknown triples produce `unchecked` warnings. Pass `--strict` to validate, export or view to make these fatal. Verified denials always fail. Read the [coverage limits](docs/sources.md) before relying on strict mode.

## Version migration

New projects use `apiVersion: archyaml/v1` with `kind: Architecture` and `spec.archimate: '3.2'`. Compact `architecture/v2` projects and self-contained `architecture/v1` models remain readable. JSON exports use the self-contained model format. See the [field mapping](docs/resources.md) to migrate one file at a time.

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

The library lives in [src/archyaml](src/archyaml) with the entry point in `cli.py`. See [library, renderer and MCP contracts](docs/interfaces.md).

See [release verification](docs/verification.md) for wheel testing and CLI comparisons in an isolated directory.
