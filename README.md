# ArchiYAML

Store each ArchiMate 3.2 element in a separate YAML file and reuse it by filename in any view. ArchiYAML validates definitions, exports JSON and renders interactive diagrams.

[**Explore the United States intelligence cycle**](https://endeavoury.github.io/ArchiYAML/) · [Agency roles](https://endeavoury.github.io/ArchiYAML/#agencies) · [Capability map](https://endeavoury.github.io/ArchiYAML/#capabilities)

Can a relief ship unload at a storm-damaged port within 72 hours? The [Port Azure walkthrough](docs/intelligence.md) follows this fictional question across 31 views, 156 elements and 190 relationships. Explore all 18 members of the United States Intelligence Community across [Enterprise](https://endeavoury.github.io/ArchiYAML/#enterprise), [Domain](https://endeavoury.github.io/ArchiYAML/#domain), [Solution](https://endeavoury.github.io/ArchiYAML/#solution) and [System](https://endeavoury.github.io/ArchiYAML/#system) architecture.

[Share a view](https://endeavoury.github.io/ArchiYAML/#view/security), [an element](https://endeavoury.github.io/ArchiYAML/#element/fbi?view=security) or [a relationship](https://endeavoury.github.io/ArchiYAML/#relationship/fbi-assignment-fbi-role?view=security) using the copy buttons in the toolbar and details panel.

## Docker viewer and API

```sh
docker compose up --build -d
```

Open [the viewer](http://127.0.0.1:8080) and select **Open YAML** to load a project folder. Select a view in the sidebar. Select an element or a relationship to inspect it. [Viewer instructions](docs/viewer.md) cover read-only mounts, colors, layout and SVG export.

![Six intelligence stages with their supporting capabilities](docs/intelligence.svg)

The [web viewer](http://127.0.0.1:8080) and [JSON API](http://127.0.0.1:8000/api) run in separate containers. Only the API reads the YAML directory. To run it independently and query a model, use the following commands.

```sh
docker compose up -d --build --wait api
curl -fsS http://127.0.0.1:8000/api/projects
curl -fsS http://127.0.0.1:8000/api/projects/intelligence.yaml/elements/briefing-service
curl -fsS http://127.0.0.1:8000/api/projects/intelligence.yaml/views/overview
```

See the [API reference](docs/api.md) for relationships, neighbors, filters, kind definitions and uploads. Stop both services with `docker compose down`.

## Give an agent architecture context

Connect an MCP client to the API's Streamable HTTP endpoint at `http://127.0.0.1:8000/mcp`. The [MCP guide](docs/mcp.md) includes client configuration, 11 read-only tools, resource URIs and access limits.

Try asking “In intelligence.yaml, who owns the briefing delivery service and which business processes depend on it? Include the relationship IDs and views.”

```sh
docker compose up --build -d --wait api
docker compose exec -T api python - < tools/check_mcp.py
```

## Create diagrams from a prompt

Follow the [quick start](#quick-start) to install ArchiYAML. Launch Codex or Claude Code from this checkout with the virtual environment active. Both discover the same [project skill](.agents/skills/archyaml/SKILL.md). MCP is optional.

In Codex, try this prompt.

```text
$archyaml Create models/briefing. The Briefing delivery application service supports a business process called Brief the decision desk. Show both in an overview. Validate strictly.
```

In Claude Code, use the same prompt with `/archyaml`, or extend the result.

```text
/archyaml Add a service inventory view to models/briefing/architecture.yaml. Reuse Briefing delivery and keep the overview intact.
```

The agent interprets the prompt and writes local files. The creation helper accepts an architecture/v1 model on stdin and refuses existing output directories. Open `models/briefing` in the viewer or check the result locally.

```sh
archyaml validate models/briefing/architecture.yaml --strict
archyaml view models/briefing/architecture.yaml overview --json
```

## Quick start

From the repository root with Python 3.11 or newer, create a virtual environment and install the CLI.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install .
```

For a first diagram, copy the [intelligence.yaml](examples/intelligence.yaml) example and its elements, change the display names and resolve the overview. The output contains the concepts and presentation settings for this view.

```sh
mkdir first
cp -r examples/elements first/
cp -n examples/intelligence.yaml first/architecture.yaml
archyaml validate first/architecture.yaml --strict
archyaml view first/architecture.yaml overview --json > first.json
```

### Build from templates

Run these commands in a new project directory. The CLI creates a project and two separate element files. The [resource guide](docs/resources.md) explains the structure and compares it with Kubernetes and Backstage.

```sh
archyaml init my-model.yaml
archyaml template BusinessProcess --name disseminate --title "Brief the decision desk" --output elements/disseminate.yaml
archyaml template ApplicationService --name briefing-service --title "Briefing delivery" --owner exercise-team --lifecycle pilot --output elements/briefing-service.yaml
```

See [the service file](examples/elements/briefing-service.yaml) for tags, ownership and output. Replace sample data with your own values. Keep `metadata.name` equal to the filename without `.yaml`. Change `metadata.title` to rename the element on a diagram.

Use the following content for `my-model.yaml`. The two views share `briefing-service.yaml`. The Serving relationship references the stable IDs.

```yaml
apiVersion: archyaml/v1
kind: Architecture
metadata:
  name: briefing
  title: Briefing workflow
  labels: {domain: analysis}
spec:
  archimate: '3.2'
  owner: exercise-team
  elements: elements
  relationships:
    - apiVersion: archyaml/v1
      kind: Serving
      metadata:
        name: briefing-service-serving-disseminate
      spec:
        source: briefing-service
        target: disseminate
  views:
    - apiVersion: archyaml/v1
      kind: View
      metadata:
        name: overview
        title: Briefing support
      spec:
        direction: TB
        nodes: [disseminate.yaml, briefing-service.yaml]
        edges: [{ref: briefing-service-serving-disseminate}]
    - apiVersion: archyaml/v1
      kind: View
      metadata:
        name: services
        title: Service inventory
      spec:
        nodes: [briefing-service.yaml]
        edges: []
```

```sh
archyaml validate my-model.yaml --strict
archyaml export my-model.yaml --json > my-model.json
archyaml view my-model.yaml services --json
```

### Explore the intelligence cycle

```sh
archyaml validate examples/intelligence.yaml --strict
archyaml export examples/intelligence.yaml --json
archyaml view examples/intelligence.yaml overview --json
archyaml view examples/intelligence.yaml agency-capabilities --json
```

Compare [model JSON](examples/intelligence.json) with [resolved view JSON](examples/overview.json). The [project](examples/intelligence.yaml) uses all 11 relationship types.

## Look up what a kind means

The [kind index](kinds.json) gives software a definition, modeling question, example, comparison and source page for each ArchiMate kind. Look up a single kind or send a model with its vocabulary to another tool.

```sh
archyaml describe ApplicationService
archyaml describe archyaml://catalog/archimate/3.2/Serving
archyaml export examples/intelligence.yaml --with-context > intelligence-context.json
archyaml view examples/intelligence.yaml capabilities --with-context > capabilities-context.json
```

With `--with-context`, read the original JSON from `data` and look up each record's `type` in `kinds`. A view includes only the kinds it uses. See the [integration guide](docs/interfaces.md#kind-context) for field meanings.

## Element files and view loading

The `spec.elements` field (`elements` in compact files) names a directory beside the project file. Each element or junction lives directly inside it as `<id>.yaml`. For example, [intelligence.yaml](examples/intelligence.yaml) names `elements` and loads [disseminate.yaml](examples/elements/disseminate.yaml) and [briefing-service.yaml](examples/elements/briefing-service.yaml). Use plain filenames, without paths or symlinks. Change the display name in one file to update every view.

For custom presentation, replace a filename in `nodes` with a mapping such as `{file: briefing-service.yaml, style: {fill: '#bde'}}`. The [intelligence cycle](examples/intelligence.yaml) also sets bounds.

The `view` command checks the project structure, then reads only the element files named by that view. It checks the selected edges and their visible endpoints. Run `validate` before committing. It checks every `.yaml` file in the element directory, all relationships and all views, including global IDs and junction degree. `export` also loads the complete project.

## Contract and assumptions

- Use UTF-8 YAML with unique string keys. Quote dates, numeric-looking strings and YAML booleans such as `'on'`. PyYAML resolves plain scalars before validation. Aliases, explicit tags, duplicate keys and non-JSON values are rejected.
- Keep IDs unique across model, elements, junctions, relationships and views. Use `^[a-z][a-z0-9._-]*$`. Rename by editing `metadata.title` (`name` in compact files). Supply nonblank names except on relationships and junctions, where they are optional.
- Model, elements, relationships and views accept optional `metadata.description` text and a `spec.properties` object containing JSON values. Keep presentation in views. See the [type reference](docs/reference.md) for all 73 snippets, directions and relationship attributes.
- Each view requires `nodes` and `edges` arrays. Include each reference once per view. Show both endpoints for every displayed edge. Supply optional `viewpoint` text, `direction` (`TB`, `BT`, `LR`, `RL`) and JSON object `style` on views, with optional style overrides on nodes and edges.
- Omit coordinates for automatic layout in the viewer. Node `bounds` contain numeric `x`, `y`, positive `width` and `height`. Edge `bendpoints` are ordered `{x, y}` pairs. Coordinates use logical units with the origin at top left.
- For editor completion, add `# yaml-language-server: $schema=./project.schema.json` atop a root project and `# yaml-language-server: $schema=../element.schema.json` atop an element file. Adjust the relative path for other directories. Reference checks and legality checks run in the CLI.

## Troubleshooting

If you remove `stage-collect` from the overview while keeping the first Triggering edge, validation reports the missing target.

```text
errors examples/intelligence.yaml: $.views[1].edges[0] (id=overview): Show target stage-collect or hide stage-plan-triggering-stage-collect
```

Restore `stage-collect.yaml` in that view's nodes or remove the edge from its edges. The underlying relationship can stay.

Errors return nonzero. JSON goes to stdout and diagnostics to stderr. Unknown triples produce `unchecked` warnings. Pass `--strict` to validate, export or view to make these fatal. Verified denials always fail. Read the [coverage limits](docs/sources.md) before relying on strict mode.

## Version migration

New projects use `apiVersion: archyaml/v1` with `kind: Architecture` and `spec.archimate: '3.2'`. Compact `architecture/v2` projects and self-contained `architecture/v1` models remain readable. JSON exports use the self-contained model format. See the [field mapping](docs/resources.md) to migrate one file at a time.

To migrate v1, move each item in `elements` into `elements/<id>.yaml` as a single mapping without the list dash. Set `elements: elements` and `format: architecture/v2`. Replace node entries like `{ref: briefing-service}` with `briefing-service.yaml`. For styled nodes replace `ref: briefing-service` with `file: briefing-service.yaml` and keep other fields. Preserve relationship IDs, endpoints and edge references. Validate the migrated project and compare its resolved views with the originals.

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
