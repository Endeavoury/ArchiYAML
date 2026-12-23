# Access

[All kinds](../README.md) · [YAML template](../../../src/contract/templates/dependency/Access.yaml) · [Resource fields](../../resources.md)

**Access** · ArchiMate 3.2 relationship · `dependency`

An active participant or behavior observes or changes passive information or material.

## When to use it

What does the participant read or write?

**Related kind** · [Flow](../Flow/README.md) — Something passes from a sender to a receiver, such as a package, message or payment.

## Example

Fulfillment reads the sales order and updates its status. The example uses `readWrite` to capture both operations.

| Field | Role | Example endpoint | Kind |
| --- | --- | --- | --- |
| `spec.source` | accessor | [Fulfill order](../../../tests/fixtures/relationship-elements/fulfill.yaml) (`fulfill`) | [BusinessProcess](../BusinessProcess/README.md) |
| `spec.target` | passive item | [Sales order](../../../tests/fixtures/relationship-elements/order.yaml) (`order`) | [BusinessObject](../BusinessObject/README.md) |

`spec.accessMode` — How the source uses the target. Allowed values are `read`, `write`, `readWrite`, `unspecified`.

Add the list item to `spec.relationships` in your manifest, as in the [complete relationship example](../../../tests/fixtures/relationships.yaml). Use endpoint IDs without the `.yaml` extension. Show the link in a view with `ref: access` in `edges` and include both endpoints in `nodes`.

```yaml
- apiVersion: archiyaml/v1
  kind: Access
  metadata:
    name: access
    title: Fulfill order → Sales order
    description: An active participant or behavior observes or changes passive information
      or material.
    labels:
      domain: logistics
      portfolio: delivery
    annotations:
      example.org/review-cycle: quarterly
      archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/Access
    tags:
    - orders
    - dependency
    links:
    - title: Architecture handbook
      url: https://example.org/docs/fulfillment
  spec:
    source: fulfill
    target: order
    accessMode: readWrite
    owner: enterprise-architecture
    system: order-fulfillment
    lifecycle: production
    properties:
      purpose: update-fulfillment-status
```

## Adapt the template

Choose a unique `metadata.name` and a descriptive `metadata.title`. Replace the sample owner, labels, links and `spec.properties` with project data or remove the optional fields.

```sh
archiyaml describe Access
archiyaml template Access --output access.yaml
```

Run the commands in a scratch directory with the [CLI installed](../../installation.md#install-the-cli). The template command creates a new file and refuses to overwrite an existing one.

[Vocabulary source](../../sources.md#kind-definitions-and-provenance) · The Open Group, N221, p. 2.
