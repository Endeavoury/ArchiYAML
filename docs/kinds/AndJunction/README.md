# And Junction

[All kinds](../README.md) · [YAML template](../../../src/contract/templates/connector/AndJunction.yaml) · [Resource fields](../../resources.md)

**AndJunction** · ArchiMate 3.2 connector · `connector`

A connector combining or splitting relationships of one type where every participating branch applies.

## When to use it

Must all branches participate?

**Related kind** · [OrJunction](../OrJunction/README.md) — A connector combining or splitting relationships of one type where at least one branch applies.

## Example

Dispatch waits for both inventory and payment checks. The two incoming branches must participate before the process continues.

Save this resource as `and-junction.yaml` in the directory named by `spec.elements`. Add `and-junction.yaml` to a view’s `nodes` and use `and-junction` as the ID in relationships.

Connect at least two relationships of the same kind to the junction before validating the project.

```yaml
apiVersion: archiyaml/v1
kind: AndJunction
metadata:
  name: and-junction
  title: Parallel checks
  description: A connector combining or splitting relationships of one type where
    every participating branch applies.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/AndJunction
  tags:
  - orders
  - connector
  links:
  - title: Architecture handbook
    url: https://example.org/docs/fulfillment
spec:
  group: connector
  owner: fulfillment-operations
  system: order-fulfillment
  lifecycle: production
  properties:
    condition: Complete inventory and payment checks
```

## Adapt the template

Choose a unique `metadata.name` and a descriptive `metadata.title`. Replace the sample owner, labels, links and `spec.properties` with project data or remove the optional fields.

```sh
archiyaml describe AndJunction
archiyaml template AndJunction --output and-junction.yaml
```

Run the commands in a scratch directory with the [CLI installed](../../installation.md#install-the-cli). The template command creates a new file and refuses to overwrite an existing one.

[Vocabulary source](../../sources.md#kind-definitions-and-provenance) · The Open Group, N221, p. 2.
