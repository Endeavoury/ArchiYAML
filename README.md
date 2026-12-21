# ArchiYAML

Define ArchiMate 3.2 concepts once in YAML and reuse their IDs across diagram views. Archiyaml validates definitions and exports JSON. This release has no graphics engine, MCP server, web UI or database.

## Quick start

From the repository root with Python 3.11 or newer, create a virtual environment and install the CLI.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install .
```

For a first diagram, copy [orders.yaml](examples/orders.yaml), change the display names and resolve the overview. The output contains everything a future renderer needs to select the concepts.

```sh
cp -n examples/orders.yaml first.yaml
archyaml validate first.yaml --strict
archyaml view first.yaml overview --json > first.json
```

### Build from templates

```sh
archyaml init my-model.yaml
archyaml types
```

`init` copies [base.yaml](base.yaml) and refuses to replace a file. `types` prints the [catalog](catalog.yaml) as JSON. Keep the two version fields and the model header. Replace the three empty arrays with the following content.

1. Copy the [business process](templates/business/BusinessProcess.yaml) and [application service](templates/application/ApplicationService.yaml) list items into `elements`. Set their IDs to `fulfill` and `tracking`.
2. Add the [Serving](templates/dependency/Serving.yaml) item to `relationships`. Its source provides functionality to its target.
3. Add two views. The second selects only the service. Changes to its name appear in both views.

```yaml
elements:
  - {id: fulfill, group: business, type: BusinessProcess, name: Fulfill order}
  - {id: tracking, group: application, type: ApplicationService, name: Order tracking}
relationships:
  - {id: serving, type: Serving, source: tracking, target: fulfill}
views:
  - id: overview
    name: Business support
    direction: TB
    nodes: [{ref: fulfill}, {ref: tracking}]
    edges: [{ref: serving}]
  - id: services
    name: Service inventory
    nodes: [{ref: tracking}]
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

## Contract and assumptions

- Use UTF-8 YAML with unique string keys. Quote dates, numeric-looking strings and YAML booleans such as `'on'`. PyYAML resolves plain scalars before validation. Aliases, explicit tags, duplicate keys and non-JSON values are rejected.
- Keep IDs unique across model, elements, junctions, relationships and views. Use `^[a-z][a-z0-9._-]*$`. Rename by editing `name`. Supply nonblank names except on relationships and junctions, where they are optional.
- Model, elements, relationships and views accept optional `description` text and a `properties` object containing JSON values. Keep presentation in views. See the [type reference](docs/reference.md) for all 73 snippets, directions and relationship attributes.
- Each view requires `nodes` and `edges` arrays. Include each reference once per view. Show both endpoints for every displayed edge. Supply optional `viewpoint` text, `direction` (`TB`, `BT`, `LR`, `RL`) and JSON object `style` on views, with optional style overrides on nodes and edges.
- Omit coordinates for automatic layout by a future renderer. Node `bounds` contain numeric `x`, `y`, positive `width` and `height`. Edge `bendpoints` are ordered `{x, y}` pairs. Coordinates use logical units with the origin at top left.
- For editor completion, add `# yaml-language-server: $schema=./model.schema.json` atop a root model. Adjust the relative path for other directories. Reference checks and legality checks run in the CLI.

## Troubleshooting

If you remove `fulfill` from the orders overview while keeping `supports`, validation reports the missing target.

```text
errors examples/orders.yaml: $.views[0].edges[0] (id=overview): Show target fulfill or hide supports
```

Restore `{ref: fulfill}` in that view's nodes or remove the edge from its edges. The underlying relationship can stay.

Errors return nonzero. JSON goes to stdout and diagnostics to stderr. Unknown triples produce `unchecked` warnings. Pass `--strict` to validate, export or view to make these fatal. Verified denials always fail. Read the [coverage limits](docs/sources.md) before relying on strict mode.

## Version migration

`architecture/v1` identifies this custom serialization. `archimate: '3.2'` selects the language version. Both are required. No legacy converter ships with v1. For a future change, branch from a validated model, map changed fields and types using the target registry, preserve IDs and update the headers together. Validate against the target rules and compare each resolved view with its previous JSON before merging.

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
