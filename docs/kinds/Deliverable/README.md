# Deliverable

[All kinds](../README.md) · [YAML template](../../../src/contract/templates/implementation_migration/Deliverable.yaml) · [Resource fields](../../resources.md)

**Deliverable** · ArchiMate 3.2 element · `implementation_migration`

A precisely identified output that a work package must produce.

## When to use it

What output can be handed over or accepted?

**Related kind** · [WorkPackage](../WorkPackage/README.md) — A defined set of implementation activities with a specified result, timeframe and resource limits.

## Example

The deployment team hands over release package 1.0 for pilot sign-off. The package is the result reviewed for acceptance.

Save this resource as `deliverable.yaml` in the directory named by `spec.elements`. Add `deliverable.yaml` to a view’s `nodes` and use `deliverable` as the ID in relationships.

```yaml
apiVersion: archiyaml/v1
kind: Deliverable
metadata:
  name: deliverable
  title: Release package
  description: A precisely identified output that a work package must produce.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/Deliverable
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
    acceptance: Pilot sign-off
    revision: '1.0'
```

## Adapt the template

Choose a unique `metadata.name` and a descriptive `metadata.title`. Replace the sample owner, labels, links and `spec.properties` with project data or remove the optional fields.

```sh
archiyaml describe Deliverable
archiyaml template Deliverable --output deliverable.yaml
```

Run the commands in a scratch directory with the [CLI installed](../../installation.md#install-the-cli). The template command creates a new file and refuses to overwrite an existing one.

[Vocabulary source](../../sources.md#kind-definitions-and-provenance) · The Open Group, N221, p. 12.
