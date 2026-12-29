# Create your first ArchiYAML model

Build a working architecture model from the terminal. You will create a project, edit its YAML and check the result with strict validation.

[Install the CLI](#install-the-cli) · [Edit YAML](#edit-yaml-from-the-cli) · [Build from templates](#build-from-templates) · [Use an agent](#create-diagrams-from-a-prompt) · [Troubleshooting](#troubleshooting)

## Install the CLI

From the repository root with Python 3.11 or newer, create a virtual environment and install the CLI.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install .
```

For a first diagram, copy the [orders.yaml](../tests/fixtures/orders.yaml) example and its elements, change the display names and resolve the overview. The output contains the concepts and presentation settings for this view.

```sh
mkdir first
cp -r tests/fixtures/orders-elements first/
cp -n tests/fixtures/orders.yaml first/architecture.yaml
archiyaml validate first/architecture.yaml --strict
archiyaml view first/architecture.yaml overview --json > first.json
```

## Edit YAML from the CLI

Use the copy in `first/` from the previous step. Commands default to `architecture.yaml` in the current directory. For a different file, specify its path before the ID, as in `archiyaml edit object orders.yaml tracking --title "Shipment tracking"`. An object is an element, and a relation connects two IDs. Use `archiyaml types` to find kinds and `archiyaml describe Serving` to check the direction of a relationship.

```sh
cd first
archiyaml
archiyaml list object
archiyaml list relation
archiyaml add object alerts --kind ApplicationService --title "Order alerts" --view overview
archiyaml edit object alerts --owner logistics --description "Notify customers about delivery changes"
archiyaml add relation notifies --kind Serving --source alerts --target fulfill --view overview
archiyaml edit relation notifies --title "Send delivery updates"
archiyaml validate --strict
```

Run `archiyaml` in a terminal to see project counts and common commands. Lists adjust to the terminal width. Set `NO_COLOR=1` for monochrome output. Pipes and redirected files receive plain text, and `--json` produces unstyled JSON.

The commands also accept `element` and `relationship`. Editing a title keeps the ID and filename. Use `--view` once for each existing view that should show the record. A view must include both endpoints before it can show a relationship. Omitting `--view` leaves view membership unchanged.

Preview a deletion with `--dry-run`. By default, deletion stops when a relationship or view still references the ID. Use `--cascade` to remove dependent relationships and their view entries as well. The following preview shows what deleting the object would affect. The last two commands remove the records individually.

```sh
archiyaml delete object alerts --cascade --dry-run
archiyaml delete relation notifies --cascade
archiyaml delete object alerts --cascade
cd ..
```

All changes are validated before writing. Add `--strict` to reject unchecked relationship rules. The CLI works with single-file models and projects with separate element files. It retains comments where possible, but YAML formatting can change. Run `archiyaml edit --help` for field options.

### Open YAML in vi

From a project directory, run `archiyaml edit` to open `architecture.yaml` in `vi`. Supply a filename to edit a different model. To focus on one object or relationship, give its ID and omit the field flags.

```sh
cd first
archiyaml edit
archiyaml edit object tracking
archiyaml edit relation supports
cd ..
```

Press `i` to insert text, then press `Esc` and type `:wq` followed by Enter to save and exit. Use `:q!` to discard unsaved changes. The CLI opens a temporary copy, validates the resulting model and checks for concurrent changes before replacing the original. If validation fails, it prints the path to a recovery draft. When editing a single record, keep its ID unchanged.

The default editor requires `vi` on your `PATH`. To select another editor, use `archiyaml config set editor nvim`. See the [terminal guide](cli.md) for interactive browsing, views, snapshots and undo. Field flags such as `--title` or `--owner` still apply updates directly. Use `--dry-run` to validate an edit without applying it.

## Build from templates

Create a project directory from the repository root. The CLI creates a project and two separate element files. The [resource guide](resources.md) explains the structure and compares it with Kubernetes and Backstage.

```sh
mkdir -p models/orders-demo
cd models/orders-demo
archiyaml init my-model.yaml
archiyaml template BusinessProcess --name fulfill --title "Fulfill order" --output elements/fulfill.yaml
archiyaml template ApplicationService --name tracking --title "Order tracking" --owner order-platform --lifecycle pilot --output elements/tracking.yaml
```

See [the service file](../tests/fixtures/enterprise-elements/tracking.yaml) for tags, ownership and output. Replace sample data with your own values. Keep `metadata.name` equal to the filename without `.yaml`. Change `metadata.title` to rename the element on a diagram.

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

Open the [viewer](viewer.md) and choose **Open YAML**. Select the entire `models/orders-demo` folder. Switch between **Business support** and **Service inventory** to see the same service in both views.

## Check a complete project

Return to the repository root for these commands.

```sh
archiyaml validate tests/fixtures/orders.yaml --strict
archiyaml export tests/fixtures/orders.yaml --json
archiyaml view tests/fixtures/orders.yaml overview --json
```

Compare [model JSON](../tests/fixtures/orders.json) with [resolved view JSON](../tests/fixtures/overview.json).

## Create diagrams from a prompt

Follow the [installation steps](#install-the-cli) to install ArchiYAML. Launch Codex or Claude Code from this checkout with the virtual environment active. Both discover the same [project skill](../src/skill/archiyaml/SKILL.md). MCP is optional.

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

## Look up what a kind means

The [kind index](../src/contract/kinds.json) gives software a definition, modeling question, example, comparison and source page for each ArchiMate kind. Look up a single kind or send a model with its vocabulary to another tool.

```sh
archiyaml describe ApplicationService
archiyaml describe archiyaml://catalog/archimate/3.2/Serving
archiyaml export tests/fixtures/orders.yaml --with-context > orders-context.json
archiyaml view tests/fixtures/orders.yaml overview --with-context > overview-context.json
```

With `--with-context`, read the original JSON from `data` and look up each record's `type` in `kinds`. A view includes only the kinds it uses. See the [integration guide](interfaces.md#kind-context) for field meanings.

## Element files and view loading

The `spec.elements` field (`elements` in compact files) names a directory beside the project file. Each element or junction lives directly inside it as `<id>.yaml`. For example, [orders.yaml](../tests/fixtures/orders.yaml) names `orders-elements` and loads [fulfill.yaml](../tests/fixtures/orders-elements/fulfill.yaml) and [tracking.yaml](../tests/fixtures/orders-elements/tracking.yaml). Use plain filenames, without paths or symlinks. Change the display name in one file to update every view.

For custom presentation, replace a filename in `nodes` with a mapping such as `{file: tracking.yaml, style: {fill: '#bde'}}`. See [explicit bounds](../tests/fixtures/enterprise.yaml) for an example.

The `view` command checks the project structure, then reads only the element files named by that view. It checks the selected edges and their visible endpoints. Run `validate` before committing. It checks every `.yaml` file in the element directory, all relationships and all views, including global IDs and junction degree. `export` also loads the complete project.

## Contract and assumptions

- Use UTF-8 YAML with unique string keys. Quote dates, numeric-looking strings and YAML booleans such as `'on'`. PyYAML resolves plain scalars before validation. Aliases, explicit tags, duplicate keys and non-JSON values are rejected.
- Keep IDs unique across model, elements, junctions, relationships and views. Use `^[a-z][a-z0-9._-]*$`. Rename by editing `metadata.title` (`name` in compact files). Supply nonblank names except on relationships and junctions, where they are optional.
- Model, elements, relationships and views accept optional `metadata.description` text and a `spec.properties` object containing JSON values. Keep presentation in views. See the [type reference](reference.md) for all 73 snippets, directions and relationship attributes.
- Each view requires `nodes` and `edges` arrays. Include each reference once per view. Show both endpoints for every displayed edge. Supply optional `viewpoint` text, `direction` (`TB`, `BT`, `LR`, `RL`) and JSON object `style` on views, with optional style overrides on nodes and edges.
- Omit coordinates for automatic layout in the viewer. Node `bounds` contain numeric `x`, `y`, positive `width` and `height`. Edge `bendpoints` are ordered `{x, y}` pairs. Coordinates use logical units with the origin at top left.
- For editor completion, add `# yaml-language-server: $schema=./src/contract/project.schema.json` atop a root project and `# yaml-language-server: $schema=../src/contract/element.schema.json` atop an element file. Adjust the relative path for other directories. Reference checks and legality checks run in the CLI.

## Troubleshooting

If you remove `fulfill` from the overview while keeping the Serving edge, validation reports the missing target.

```text
errors tests/fixtures/orders.yaml: $.views[0].edges[0] (id=overview): Show target fulfill or hide supports
```

Restore `fulfill.yaml` in that view's nodes or remove the edge from its edges. The underlying relationship can stay.

Errors return nonzero. JSON goes to stdout and diagnostics to stderr. Unknown triples produce `unchecked` warnings. Pass `--strict` to validate, export or view to make these fatal. Verified denials always fail. Read the [coverage limits](sources.md) before relying on strict mode.

## Version migration

New projects use `apiVersion: archiyaml/v1` with `kind: Architecture` and `spec.archimate: '3.2'`. Compact `architecture/v2` projects and self-contained `architecture/v1` models remain readable. JSON exports use the self-contained model format. See the [field mapping](resources.md) to migrate one file at a time.

To migrate v1, move each item in `elements` into `elements/<id>.yaml` as a single mapping without the list dash. Set `elements: elements` and `format: architecture/v2`. Replace node entries like `{ref: tracking}` with `tracking.yaml`. For styled nodes replace `ref: tracking` with `file: tracking.yaml` and keep other fields. Preserve relationship IDs, endpoints and edge references. Validate the migrated project and compare its resolved views with the originals.

## Start from a complete project

Run `archiyaml scaffold service models/service` for one view or `archiyaml scaffold layered models/delivery` for four views. Both require a new directory. Use `archiyaml validate models/delivery/architecture.yaml --json --strict` for machine-readable diagnostics. Exit code 1 indicates errors. Locations refer to the normalized project unless parsing failed in a source file.

In Claude Code ask `/archiyaml Scaffold a layered project at models/delivery and validate strictly`. In Codex use `$archiyaml Scaffold a layered project at models/delivery and validate strictly`.
