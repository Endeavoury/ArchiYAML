# Association

[All kinds](../README.md) · [YAML template](../../../src/contract/templates/dependency/Association.yaml) · [Resource fields](../../resources.md)

**Association** · ArchiMate 3.2 relationship · `dependency`

A connection whose meaning is unspecified or is outside the more specific relationship kinds.

## When to use it

Is there a relevant link without a more precise relationship type?

**Related kind** · [Serving](../Serving/README.md) — A provider makes its functionality available for use by a consumer.

## Example

The dispatch queue links a dispatcher to a sales order. This example gives the link a direction without asserting that the dispatcher edits the order.

| Field | Role | Example endpoint | Kind |
| --- | --- | --- | --- |
| `spec.source` | first concept | [Dispatcher](../../../tests/fixtures/relationship-elements/dispatcher.yaml) (`dispatcher`) | [BusinessRole](../BusinessRole/README.md) |
| `spec.target` | second concept | [Sales order](../../../tests/fixtures/relationship-elements/order.yaml) (`order`) | [BusinessObject](../BusinessObject/README.md) |

`spec.directed` — True for source to target direction (default undirected).

Add the list item to `spec.relationships` in your manifest, as in the [complete relationship example](../../../tests/fixtures/relationships.yaml). Use endpoint IDs without the `.yaml` extension. Show the link in a view with `ref: association` in `edges` and include both endpoints in `nodes`.

```yaml
- apiVersion: archiyaml/v1
  kind: Association
  metadata:
    name: association
    title: Dispatcher → Sales order
    description: A connection whose meaning is unspecified or is outside the more
      specific relationship kinds.
    labels:
      domain: logistics
      portfolio: delivery
    annotations:
      example.org/review-cycle: quarterly
      archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/Association
    tags:
    - orders
    - dependency
    links:
    - title: Architecture handbook
      url: https://example.org/docs/fulfillment
  spec:
    source: dispatcher
    target: order
    directed: true
    owner: enterprise-architecture
    system: order-fulfillment
    lifecycle: production
    properties:
      context: dispatch-queue
```

## Adapt the template

Choose a unique `metadata.name` and a descriptive `metadata.title`. Replace the sample owner, labels, links and `spec.properties` with project data or remove the optional fields.

```sh
archiyaml describe Association
archiyaml template Association --output association.yaml
```

Run the commands in a scratch directory with the [CLI installed](../../installation.md#install-the-cli). The template command creates a new file and refuses to overwrite an existing one.

[Vocabulary source](../../sources.md#kind-definitions-and-provenance) · The Open Group, N221, p. 2.
