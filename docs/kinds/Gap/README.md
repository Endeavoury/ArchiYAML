# Gap

[All kinds](../README.md) · [YAML template](../../../src/contract/templates/implementation_migration/Gap.yaml) · [Resource fields](../../resources.md)

**Gap** · ArchiMate 3.2 element · `implementation_migration`

A stated difference between two relatively stable architecture states.

## When to use it

What differs between the baseline and target states?

**Related kind** · [Requirement](../Requirement/README.md) — A specific property or behavior needed from a particular system in the architecture.

## Example

The manual dispatch baseline lacks the tracking integration needed for automated dispatch. Record the missing integration to explain what must change.

Save this resource as `gap.yaml` in the directory named by `spec.elements`. Add `gap.yaml` to a view’s `nodes` and use `gap` as the ID in relationships.

```yaml
apiVersion: archiyaml/v1
kind: Gap
metadata:
  name: gap
  title: Missing tracking integration
  description: A stated difference between two relatively stable architecture states.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/Gap
  tags:
  - orders
  - implementation-migration
  links:
  - title: Architecture handbook
    url: https://example.org/docs/fulfillment
spec:
  group: implementation_migration
  owner: delivery-program
  system: order-fulfillment
  lifecycle: production
  properties:
    baseline: manual-dispatch
    target: automated-dispatch
    severity: high
```

## Adapt the template

Choose a unique `metadata.name` and a descriptive `metadata.title`. Replace the sample owner, labels, links and `spec.properties` with project data or remove the optional fields.

```sh
archiyaml describe Gap
archiyaml template Gap --output gap.yaml
```

Run the commands in a scratch directory with the [CLI installed](../../installation.md#install-the-cli). The template command creates a new file and refuses to overwrite an existing one.

[Vocabulary source](../../sources.md#kind-definitions-and-provenance) · The Open Group, N221, p. 12.
