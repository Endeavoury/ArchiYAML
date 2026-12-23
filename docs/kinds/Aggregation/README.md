# Aggregation

[All kinds](../README.md) · [YAML template](../../../src/contract/templates/structural/Aggregation.yaml) · [Resource fields](../../resources.md)

**Aggregation** · ArchiMate 3.2 relationship · `structural`

A collection brings together members that can retain their independent identities.

## When to use it

Which members are collected together?

**Related kind** · [Composition](../Composition/README.md) — A whole includes a constituent as an integral part of its structure.

## Example

Regional operations groups the north depot with other sites. The depot can still be described independently of this grouping.

| Field | Role | Example endpoint | Kind |
| --- | --- | --- | --- |
| `spec.source` | collection | [Regional operations](../../../tests/fixtures/relationship-elements/team.yaml) (`team`) | [BusinessActor](../BusinessActor/README.md) |
| `spec.target` | member | [North depot](../../../tests/fixtures/relationship-elements/depot.yaml) (`depot`) | [BusinessActor](../BusinessActor/README.md) |

Add the list item to `spec.relationships` in your manifest, as in the [complete relationship example](../../../tests/fixtures/relationships.yaml). Use endpoint IDs without the `.yaml` extension. Show the link in a view with `ref: aggregation` in `edges` and include both endpoints in `nodes`.

```yaml
- apiVersion: archiyaml/v1
  kind: Aggregation
  metadata:
    name: aggregation
    title: Regional operations → North depot
    description: A collection brings together members that can retain their independent
      identities.
    labels:
      domain: logistics
      portfolio: delivery
    annotations:
      example.org/review-cycle: quarterly
      archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/Aggregation
    tags:
    - orders
    - structural
    links:
    - title: Architecture handbook
      url: https://example.org/docs/fulfillment
  spec:
    source: team
    target: depot
    owner: enterprise-architecture
    system: order-fulfillment
    lifecycle: production
    properties:
      membership: regional
```

## Adapt the template

Choose a unique `metadata.name` and a descriptive `metadata.title`. Replace the sample owner, labels, links and `spec.properties` with project data or remove the optional fields.

```sh
archiyaml describe Aggregation
archiyaml template Aggregation --output aggregation.yaml
```

Run the commands in a scratch directory with the [CLI installed](../../installation.md#install-the-cli). The template command creates a new file and refuses to overwrite an existing one.

[Vocabulary source](../../sources.md#kind-definitions-and-provenance) · The Open Group, N221, p. 2.
