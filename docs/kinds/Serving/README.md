# Serving

[All kinds](../README.md) · [YAML template](../../../src/contract/templates/dependency/Serving.yaml) · [Resource fields](../../resources.md)

**Serving** · ArchiMate 3.2 relationship · `dependency`

A provider makes its functionality available for use by a consumer.

## When to use it

Which provider supports this consumer?

**Related kind** · [Realization](../Realization/README.md) — A concrete concept helps create, maintain or implement a more abstract concept.

## Example

The fulfillment process uses order tracking to answer delivery questions. Draw the link from the tracking service to the process that uses it.

| Field | Role | Example endpoint | Kind |
| --- | --- | --- | --- |
| `spec.source` | provider | [Order tracking](../../../tests/fixtures/relationship-elements/tracking.yaml) (`tracking`) | [ApplicationService](../ApplicationService/README.md) |
| `spec.target` | consumer | [Fulfill order](../../../tests/fixtures/relationship-elements/fulfill.yaml) (`fulfill`) | [BusinessProcess](../BusinessProcess/README.md) |

Add the list item to `spec.relationships` in your manifest, as in the [complete relationship example](../../../tests/fixtures/relationships.yaml). Use endpoint IDs without the `.yaml` extension. Show the link in a view with `ref: serving` in `edges` and include both endpoints in `nodes`.

```yaml
- apiVersion: archiyaml/v1
  kind: Serving
  metadata:
    name: serving
    title: Order tracking → Fulfill order
    description: A provider makes its functionality available for use by a consumer.
    labels:
      domain: logistics
      portfolio: delivery
    annotations:
      example.org/review-cycle: quarterly
      archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/Serving
    tags:
    - orders
    - dependency
    links:
    - title: Architecture handbook
      url: https://example.org/docs/fulfillment
  spec:
    source: tracking
    target: fulfill
    owner: enterprise-architecture
    system: order-fulfillment
    lifecycle: production
    properties:
      criticality: high
      fallback: manual-tracking
```

## Adapt the template

Choose a unique `metadata.name` and a descriptive `metadata.title`. Replace the sample owner, labels, links and `spec.properties` with project data or remove the optional fields.

```sh
archiyaml describe Serving
archiyaml template Serving --output serving.yaml
```

Run the commands in a scratch directory with the [CLI installed](../../installation.md#install-the-cli). The template command creates a new file and refuses to overwrite an existing one.

[Vocabulary source](../../sources.md#kind-definitions-and-provenance) · The Open Group, N221, p. 2.
