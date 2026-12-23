# Realization

[All kinds](../README.md) · [YAML template](../../../src/contract/templates/structural/Realization.yaml) · [Resource fields](../../resources.md)

**Realization** · ArchiMate 3.2 relationship · `structural`

A concrete concept helps create, maintain or implement a more abstract concept.

## When to use it

What concrete implementation makes this abstraction possible?

**Related kind** · [Serving](../Serving/README.md) — A provider makes its functionality available for use by a consumer.

## Example

Calculating arrival times implements part of the order tracking service. Start at the calculation and point to the service it helps deliver.

| Field | Role | Example endpoint | Kind |
| --- | --- | --- | --- |
| `spec.source` | concrete implementation | [Compute arrival time](../../../tests/fixtures/relationship-elements/compute.yaml) (`compute`) | [ApplicationFunction](../ApplicationFunction/README.md) |
| `spec.target` | abstraction | [Order tracking](../../../tests/fixtures/relationship-elements/tracking.yaml) (`tracking`) | [ApplicationService](../ApplicationService/README.md) |

Add the list item to `spec.relationships` in your manifest, as in the [complete relationship example](../../../tests/fixtures/relationships.yaml). Use endpoint IDs without the `.yaml` extension. Show the link in a view with `ref: realization` in `edges` and include both endpoints in `nodes`.

```yaml
- apiVersion: archiyaml/v1
  kind: Realization
  metadata:
    name: realization
    title: Compute arrival time → Order tracking
    description: A concrete concept helps create, maintain or implement a more abstract
      concept.
    labels:
      domain: logistics
      portfolio: delivery
    annotations:
      example.org/review-cycle: quarterly
      archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/Realization
    tags:
    - orders
    - structural
    links:
    - title: Architecture handbook
      url: https://example.org/docs/fulfillment
  spec:
    source: compute
    target: tracking
    owner: enterprise-architecture
    system: order-fulfillment
    lifecycle: production
    properties:
      evidence: arrival-estimate-acceptance-test
```

## Adapt the template

Choose a unique `metadata.name` and a descriptive `metadata.title`. Replace the sample owner, labels, links and `spec.properties` with project data or remove the optional fields.

```sh
archiyaml describe Realization
archiyaml template Realization --output realization.yaml
```

Run the commands in a scratch directory with the [CLI installed](../../installation.md#install-the-cli). The template command creates a new file and refuses to overwrite an existing one.

[Vocabulary source](../../sources.md#kind-definitions-and-provenance) · The Open Group, N221, p. 2.
