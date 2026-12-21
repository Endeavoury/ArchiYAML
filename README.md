# ArchiYAML

Store each ArchiMate 3.2 element in a separate YAML file and reuse it by filename in any view. Archiyaml validates definitions and exports JSON. This release has no graphics engine, MCP server, web UI or database.

## Quick start

From the repository root with Python 3.11 or newer, create a virtual environment and install the CLI.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install .
```

For a first diagram, copy [orders.yaml](examples/orders.yaml), change the display names and resolve the overview. The output contains everything a future renderer needs to select the concepts.

```sh
cp -r examples/orders-elements .
cp -n examples/orders.yaml first.yaml
archyaml validate first.yaml --strict
archyaml view first.yaml overview --json > first.json
```

### Build from templates

```sh
archyaml init my-model.yaml
archyaml types
```

`init` creates a [project file](base.yaml) and an adjacent `elements/` directory. It refuses to overwrite a project file. Use a separate project directory for each independent model. `types` prints the [catalog](catalog.yaml) as JSON.

1. Copy [BusinessProcess.yaml](templates/business/BusinessProcess.yaml) to `elements/fulfill.yaml` and set `id: fulfill`.
2. Copy [ApplicationService.yaml](templates/application/ApplicationService.yaml) to `elements/tracking.yaml` and set `id: tracking`. Each file contains a single mapping. See the [finished service](examples/orders-elements/tracking.yaml).
3. Keep the two version fields and model header. Replace the rest of `my-model.yaml` with the following lines. The [Serving](templates/dependency/Serving.yaml) relationship uses IDs. Both views load the same service file.

```yaml
elements: elements
relationships:
  - {id: serving, type: Serving, source: tracking, target: fulfill}
views:
  - id: overview
    name: Business support
    direction: TB
    nodes: [fulfill.yaml, tracking.yaml]
    edges: [{ref: serving}]
  - id: services
    name: Service inventory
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

## Element files and view loading

The `elements` field names a directory beside the project file. Each element or junction lives directly inside it as `<id>.yaml`. For example, [orders.yaml](examples/orders.yaml) names `orders-elements` and loads [fulfill.yaml](examples/orders-elements/fulfill.yaml) and [tracking.yaml](examples/orders-elements/tracking.yaml). Use plain filenames, without paths or symlinks. Change the display name in one file to update every view.

For custom presentation, replace a filename in `nodes` with a mapping such as `{file: tracking.yaml, style: {fill: '#bde'}}`. The [enterprise example](examples/enterprise.yaml) also sets bounds.

The `view` command checks the project structure, then reads only the element files named by that view. It checks the selected edges and their visible endpoints. Run `validate` before committing. It checks every `.yaml` file in the element directory, all relationships and all views, including global IDs and junction degree. `export` also loads the complete project.

## Contract and assumptions

- Use UTF-8 YAML with unique string keys. Quote dates, numeric-looking strings and YAML booleans such as `'on'`. PyYAML resolves plain scalars before validation. Aliases, explicit tags, duplicate keys and non-JSON values are rejected.
- Keep IDs unique across model, elements, junctions, relationships and views. Use `^[a-z][a-z0-9._-]*$`. Rename by editing `name`. Supply nonblank names except on relationships and junctions, where they are optional.
- Model, elements, relationships and views accept optional `description` text and a `properties` object containing JSON values. Keep presentation in views. See the [type reference](docs/reference.md) for all 73 snippets, directions and relationship attributes.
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

New projects use `architecture/v2` and `archimate: '3.2'`. The CLI still reads self-contained v1 models and exports self-contained v1 JSON so consumers can work without the source directory.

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
