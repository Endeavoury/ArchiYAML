# Authoring ArchiYAML resources

Write a project manifest, define reusable elements and reference them from relationships and views. Each example shows the corresponding YAML fields.

Use [Architecture](../tests/fixtures/enterprise.yaml) for a project, [ApplicationService](../tests/fixtures/enterprise-elements/tracking.yaml) for a service and [Serving](../src/contract/templates/dependency/Serving.yaml) for a relationship. Each resource has the same four top-level fields.

```yaml
apiVersion: archiyaml/v1
kind: ApplicationService
metadata:
  name: tracking
  title: Order tracking
  description: Give dispatchers the latest carrier scan and estimated arrival.
  labels:
    domain: logistics
    criticality: high
  annotations:
    example.org/service-id: svc-042
  tags: [orders, customer-facing]
  links:
    - title: Tracking runbook
      url: https://example.org/runbooks/tracking
spec:
  group: application
  owner: order-platform
  system: order-fulfillment
  lifecycle: pilot
  properties:
    availabilityPercent: 99.9
    latencyP95Ms: 250
    supportWindow: 24x7
```

Save this as `tracking.yaml` in the project's element directory. A view includes it with `nodes: [tracking.yaml]`. A relationship targets it with `target: tracking`. Keep coordinates and styling in the view.

## Design choices

| Source | Pattern used in ArchiYAML |
| --- | --- |
| [Kubernetes objects](https://kubernetes.io/docs/concepts/overview/working-with-objects/) | A version and kind identify the document. Metadata describes it and the specification holds its content. |
| [Kubernetes labels](https://kubernetes.io/docs/concepts/overview/working-with-objects/labels/) and [annotations](https://kubernetes.io/docs/concepts/overview/working-with-objects/annotations/) | Use labels for categories and annotations for additional information such as an external identifier. Views select explicit filenames. |
| [Backstage catalog descriptors](https://backstage.io/docs/features/software-catalog/descriptor-format/) | Separate the stable name from the human title. Include ownership, lifecycle, system, tags and links. |
| [Backstage Software Templates](https://backstage.io/docs/features/software-templates/writing-templates/) | Supply parameters to a reusable template. ArchiYAML generates local data files without running workflow steps. |

These are ArchiYAML documents. Kubernetes and Backstage have their own APIs, kinds and validation rules. ArchiYAML does not deploy workloads, register catalog entities, resolve remote references or run controllers.

## Template commands

Use `archiyaml types` to inspect the catalog. Each of the [73 templates](reference.md) supplies editable logistics examples. Review all values before committing, especially team assignments, production status, example.org URLs and performance targets. Example properties describe a particular scenario. They are optional and have no built-in operational effect.

```sh
archiyaml template ApplicationService --name tracking --owner order-platform
archiyaml template Capability --name dispatch --title "Automated dispatch" --output elements/dispatch.yaml
archiyaml template Serving --name supports --source tracking --target fulfill --output serving.yaml
```

With no output path, the CLI prints a JSON preview. With `--output` it creates YAML and refuses to overwrite an existing file. Run `archiyaml init my-model.yaml` first to create the element directory. Relationship templates are list items. Copy the contents of `serving.yaml` under `spec.relationships` and indent them to match the list. Keep relationship snippets outside the element directory.

Use `--name`, `--title`, `--owner`, `--system` and `--lifecycle` to customize any catalog entry. Only relationships accept `--source` and `--target`. Changing an endpoint removes the example title unless you supply one. To create a project use `init`. Copy a view from the [two-view example](getting-started.md#build-from-templates) into `spec.views`.

## Fields and migration

The CLI reads existing compact projects and allows rich and compact records in the same project. Migrate one element at a time while keeping filenames unchanged. The loader normalizes the following fields for the library and JSON exports.

| Resource field | Meaning | Normalized field |
| --- | --- | --- |
| `apiVersion` | Required resource version `archiyaml/v1` | Consumed during loading |
| `kind` | Architecture, View or a catalog type | Record placement or `type` |
| `metadata.name` | Required unique lowercase ID | `id` |
| `metadata.title` | Display text, required except on junctions and relationships | `name` |
| `metadata.description` | Optional explanatory text | `description` |
| `metadata.labels`, `metadata.annotations` | String keys and string values. Quote numbers and booleans. | Same fields under `metadata` |
| `metadata.tags`, `metadata.links` | Unique text tags and links with title, HTTP(S) URL and optional icon | Same fields under `metadata` |
| `spec.owner`, `spec.system`, `spec.lifecycle` | Optional nonblank team, system and lifecycle strings | Fields under `metadata` |
| `spec.properties` | Optional JSON object for custom data | `properties` |

Architecture puts `archimate`, `elements`, `relationships` and `views` in its spec. View requires `nodes` and `edges` there. Elements and junctions require the catalog group. Relationships require source and target IDs and accept only their own optional attributes. Run `archiyaml validate my-model.yaml --strict` to check the assembled project. Check the [rule coverage](sources.md) when a combination is unchecked.
