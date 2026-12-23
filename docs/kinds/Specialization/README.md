# Specialization

[All kinds](../README.md) · [YAML template](../../../src/contract/templates/other/Specialization.yaml) · [Resource fields](../../resources.md)

**Specialization** · ArchiMate 3.2 relationship · `other`

A specific concept is a particular kind of a more general concept.

## When to use it

Which concept is the more specific case?

**Related kind** · [Composition](../Composition/README.md) — A whole includes a constituent as an integral part of its structure.

## Example

A senior dispatcher has the responsibilities of a dispatcher and can also approve exceptions. Start with the more specific role.

| Field | Role | Example endpoint | Kind |
| --- | --- | --- | --- |
| `spec.source` | specific concept | [Senior dispatcher](../../../tests/fixtures/relationship-elements/senior.yaml) (`senior`) | [BusinessRole](../BusinessRole/README.md) |
| `spec.target` | general concept | [Dispatcher](../../../tests/fixtures/relationship-elements/dispatcher.yaml) (`dispatcher`) | [BusinessRole](../BusinessRole/README.md) |

Add the list item to `spec.relationships` in your manifest, as in the [complete relationship example](../../../tests/fixtures/relationships.yaml). Use endpoint IDs without the `.yaml` extension. Show the link in a view with `ref: specialization` in `edges` and include both endpoints in `nodes`.

```yaml
- apiVersion: archiyaml/v1
  kind: Specialization
  metadata:
    name: specialization
    title: Senior dispatcher → Dispatcher
    description: A specific concept is a particular kind of a more general concept.
    labels:
      domain: logistics
      portfolio: delivery
    annotations:
      example.org/review-cycle: quarterly
      archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/Specialization
    tags:
    - orders
    - other
    links:
    - title: Architecture handbook
      url: https://example.org/docs/fulfillment
  spec:
    source: senior
    target: dispatcher
    owner: enterprise-architecture
    system: order-fulfillment
    lifecycle: production
    properties:
      additionalAuthority: approve-exceptions
```

## Adapt the template

Choose a unique `metadata.name` and a descriptive `metadata.title`. Replace the sample owner, labels, links and `spec.properties` with project data or remove the optional fields.

```sh
archiyaml describe Specialization
archiyaml template Specialization --output specialization.yaml
```

Run the commands in a scratch directory with the [CLI installed](../../installation.md#install-the-cli). The template command creates a new file and refuses to overwrite an existing one.

[Vocabulary source](../../sources.md#kind-definitions-and-provenance) · The Open Group, N221, p. 2.
