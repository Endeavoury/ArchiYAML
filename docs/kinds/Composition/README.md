# Composition

[All kinds](../README.md) · [YAML template](../../../src/contract/templates/structural/Composition.yaml) · [Resource fields](../../resources.md)

**Composition** · ArchiMate 3.2 relationship · `structural`

A whole includes a constituent as an integral part of its structure.

## When to use it

Which concept forms an integral part of this whole?

**Related kind** · [Aggregation](../Aggregation/README.md) — A collection brings together members that can retain their independent identities.

## Example

Packing is an integral step of order fulfillment. Start at the whole process and point to its constituent step.

| Field | Role | Example endpoint | Kind |
| --- | --- | --- | --- |
| `spec.source` | whole | [Fulfill order](../../../tests/fixtures/relationship-elements/fulfill.yaml) (`fulfill`) | [BusinessProcess](../BusinessProcess/README.md) |
| `spec.target` | integral part | [Pack order](../../../tests/fixtures/relationship-elements/pack.yaml) (`pack`) | [BusinessProcess](../BusinessProcess/README.md) |

Add the list item to `spec.relationships` in your manifest, as in the [complete relationship example](../../../tests/fixtures/relationships.yaml). Use endpoint IDs without the `.yaml` extension. Show the link in a view with `ref: composition` in `edges` and include both endpoints in `nodes`.

```yaml
- apiVersion: archiyaml/v1
  kind: Composition
  metadata:
    name: composition
    title: Fulfill order → Pack order
    description: A whole includes a constituent as an integral part of its structure.
    labels:
      domain: logistics
      portfolio: delivery
    annotations:
      example.org/review-cycle: quarterly
      archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/Composition
    tags:
    - orders
    - structural
    links:
    - title: Architecture handbook
      url: https://example.org/docs/fulfillment
  spec:
    source: fulfill
    target: pack
    owner: enterprise-architecture
    system: order-fulfillment
    lifecycle: production
    properties:
      partResponsibility: Pack the confirmed order
```

## Adapt the template

Choose a unique `metadata.name` and a descriptive `metadata.title`. Replace the sample owner, labels, links and `spec.properties` with project data or remove the optional fields.

```sh
archiyaml describe Composition
archiyaml template Composition --output composition.yaml
```

Run the commands in a scratch directory with the [CLI installed](../../installation.md#install-the-cli). The template command creates a new file and refuses to overwrite an existing one.

[Vocabulary source](../../sources.md#kind-definitions-and-provenance) · The Open Group, N221, p. 2.
