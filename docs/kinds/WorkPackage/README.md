# Work Package

[All kinds](../README.md) · [YAML template](../../../src/contract/templates/implementation_migration/WorkPackage.yaml) · [Resource fields](../../resources.md)

**WorkPackage** · ArchiMate 3.2 element · `implementation_migration`

A defined set of implementation activities with a specified result, timeframe and resource limits.

## When to use it

What work is budgeted and scheduled to deliver the change?

**Related kind** · [Deliverable](../Deliverable/README.md) — A precisely identified output that a work package must produce.

## Example

The team budgets €45,000 to deploy tracking between March and May 2026. The work package groups the tasks within that scope.

Save this resource as `work-package.yaml` in the directory named by `spec.elements`. Add `work-package.yaml` to a view’s `nodes` and use `work-package` as the ID in relationships.

```yaml
apiVersion: archiyaml/v1
kind: WorkPackage
metadata:
  name: work-package
  title: Deploy tracking
  description: A defined set of implementation activities with a specified result,
    timeframe and resource limits.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/WorkPackage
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
    start: '2026-03-01'
    finish: '2026-05-31'
    budgetEUR: 45000
```

## Adapt the template

Choose a unique `metadata.name` and a descriptive `metadata.title`. Replace the sample owner, labels, links and `spec.properties` with project data or remove the optional fields.

```sh
archiyaml describe WorkPackage
archiyaml template WorkPackage --output work-package.yaml
```

Run the commands in a scratch directory with the [CLI installed](../../installation.md#install-the-cli). The template command creates a new file and refuses to overwrite an existing one.

[Vocabulary source](../../sources.md#kind-definitions-and-provenance) · The Open Group, N221, p. 12.
