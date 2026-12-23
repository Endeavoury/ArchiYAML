# Triggering

[All kinds](../README.md) · [YAML template](../../../src/contract/templates/dynamic/Triggering.yaml) · [Resource fields](../../resources.md)

**Triggering** · ArchiMate 3.2 relationship · `dynamic`

One occurrence or behavior precedes or causes another in time.

## When to use it

What starts or precedes the next behavior?

**Related kind** · [Flow](../Flow/README.md) — Something passes from a sender to a receiver, such as a package, message or payment.

## Example

Receipt of an order starts fulfillment once payment is confirmed. The event precedes the process it triggers.

| Field | Role | Example endpoint | Kind |
| --- | --- | --- | --- |
| `spec.source` | predecessor | [Order received](../../../tests/fixtures/relationship-elements/received.yaml) (`received`) | [BusinessEvent](../BusinessEvent/README.md) |
| `spec.target` | successor | [Fulfill order](../../../tests/fixtures/relationship-elements/fulfill.yaml) (`fulfill`) | [BusinessProcess](../BusinessProcess/README.md) |

Add the list item to `spec.relationships` in your manifest, as in the [complete relationship example](../../../tests/fixtures/relationships.yaml). Use endpoint IDs without the `.yaml` extension. Show the link in a view with `ref: triggering` in `edges` and include both endpoints in `nodes`.

```yaml
- apiVersion: archiyaml/v1
  kind: Triggering
  metadata:
    name: triggering
    title: Order received → Fulfill order
    description: One occurrence or behavior precedes or causes another in time.
    labels:
      domain: logistics
      portfolio: delivery
    annotations:
      example.org/review-cycle: quarterly
      archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/Triggering
    tags:
    - orders
    - dynamic
    links:
    - title: Architecture handbook
      url: https://example.org/docs/fulfillment
  spec:
    source: received
    target: fulfill
    owner: fulfillment-operations
    system: order-fulfillment
    lifecycle: production
    properties:
      condition: Payment confirmed
```

## Adapt the template

Choose a unique `metadata.name` and a descriptive `metadata.title`. Replace the sample owner, labels, links and `spec.properties` with project data or remove the optional fields.

```sh
archiyaml describe Triggering
archiyaml template Triggering --output triggering.yaml
```

Run the commands in a scratch directory with the [CLI installed](../../installation.md#install-the-cli). The template command creates a new file and refuses to overwrite an existing one.

[Vocabulary source](../../sources.md#kind-definitions-and-provenance) · The Open Group, N221, p. 2.
