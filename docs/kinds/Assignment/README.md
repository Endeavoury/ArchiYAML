# Assignment

[All kinds](../README.md) · [YAML template](../../../src/contract/templates/structural/Assignment.yaml) · [Resource fields](../../resources.md)

**Assignment** · ArchiMate 3.2 relationship · `structural`

A participant takes on responsibility for a role, behavior, storage or execution.

## When to use it

Who performs the work or what hosts the item?

**Related kind** · [Realization](../Realization/README.md) — A concrete concept helps create, maintain or implement a more abstract concept.

## Example

The north depot takes on the dispatcher role during the weekday shift. The actor is the source and the responsibility is the target.

| Field | Role | Example endpoint | Kind |
| --- | --- | --- | --- |
| `spec.source` | responsible participant or host | [North depot](../../../tests/fixtures/relationship-elements/depot.yaml) (`depot`) | [BusinessActor](../BusinessActor/README.md) |
| `spec.target` | role, behavior or hosted item | [Dispatcher](../../../tests/fixtures/relationship-elements/dispatcher.yaml) (`dispatcher`) | [BusinessRole](../BusinessRole/README.md) |

Add the list item to `spec.relationships` in your manifest, as in the [complete relationship example](../../../tests/fixtures/relationships.yaml). Use endpoint IDs without the `.yaml` extension. Show the link in a view with `ref: assignment` in `edges` and include both endpoints in `nodes`.

```yaml
- apiVersion: archiyaml/v1
  kind: Assignment
  metadata:
    name: assignment
    title: North depot → Dispatcher
    description: A participant takes on responsibility for a role, behavior, storage
      or execution.
    labels:
      domain: logistics
      portfolio: delivery
    annotations:
      example.org/review-cycle: quarterly
      archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/Assignment
    tags:
    - orders
    - structural
    links:
    - title: Architecture handbook
      url: https://example.org/docs/fulfillment
  spec:
    source: depot
    target: dispatcher
    owner: enterprise-architecture
    system: order-fulfillment
    lifecycle: production
    properties:
      coverage: weekday-shift
```

## Adapt the template

Choose a unique `metadata.name` and a descriptive `metadata.title`. Replace the sample owner, labels, links and `spec.properties` with project data or remove the optional fields.

```sh
archiyaml describe Assignment
archiyaml template Assignment --output assignment.yaml
```

Run the commands in a scratch directory with the [CLI installed](../../installation.md#install-the-cli). The template command creates a new file and refuses to overwrite an existing one.

[Vocabulary source](../../sources.md#kind-definitions-and-provenance) · The Open Group, N221, p. 2.
