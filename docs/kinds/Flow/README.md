# Flow

[All kinds](../README.md) · [YAML template](../../../src/contract/templates/dynamic/Flow.yaml) · [Resource fields](../../resources.md)

**Flow** · ArchiMate 3.2 relationship · `dynamic`

Something passes from a sender to a receiver, such as a package, message or payment.

## When to use it

What is transferred and between whom?

**Related kind** · [Triggering](../Triggering/README.md) — One occurrence or behavior precedes or causes another in time.

## Example

Packing passes a parcel to shipping. The label identifies the packed goods that move between the two processes.

| Field | Role | Example endpoint | Kind |
| --- | --- | --- | --- |
| `spec.source` | sender | [Pack order](../../../tests/fixtures/relationship-elements/pack.yaml) (`pack`) | [BusinessProcess](../BusinessProcess/README.md) |
| `spec.target` | receiver | [Ship order](../../../tests/fixtures/relationship-elements/ship.yaml) (`ship`) | [BusinessProcess](../BusinessProcess/README.md) |

`spec.label` — Item transferred along the flow.

Add the list item to `spec.relationships` in your manifest, as in the [complete relationship example](../../../tests/fixtures/relationships.yaml). Use endpoint IDs without the `.yaml` extension. Show the link in a view with `ref: flow` in `edges` and include both endpoints in `nodes`.

```yaml
- apiVersion: archiyaml/v1
  kind: Flow
  metadata:
    name: flow
    title: Pack order → Ship order
    description: Something passes from a sender to a receiver, such as a package,
      message or payment.
    labels:
      domain: logistics
      portfolio: delivery
    annotations:
      example.org/review-cycle: quarterly
      archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/Flow
    tags:
    - orders
    - dynamic
    links:
    - title: Architecture handbook
      url: https://example.org/docs/fulfillment
  spec:
    source: pack
    target: ship
    label: Packed goods
    owner: fulfillment-operations
    system: order-fulfillment
    lifecycle: production
    properties:
      unit: parcel
      frequency: per-order
```

## Adapt the template

Choose a unique `metadata.name` and a descriptive `metadata.title`. Replace the sample owner, labels, links and `spec.properties` with project data or remove the optional fields.

```sh
archiyaml describe Flow
archiyaml template Flow --output flow.yaml
```

Run the commands in a scratch directory with the [CLI installed](../../installation.md#install-the-cli). The template command creates a new file and refuses to overwrite an existing one.

[Vocabulary source](../../sources.md#kind-definitions-and-provenance) · The Open Group, N221, p. 2.
