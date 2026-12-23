# Or Junction

[All kinds](../README.md) · [YAML template](../../../src/contract/templates/connector/OrJunction.yaml) · [Resource fields](../../resources.md)

**OrJunction** · ArchiMate 3.2 connector · `connector`

A connector combining or splitting relationships of one type where at least one branch applies.

## When to use it

Can one or several branches participate?

**Related kind** · [AndJunction](../AndJunction/README.md) — A connector combining or splitting relationships of one type where every participating branch applies.

## Example

Dispatch can select one or more eligible carriers. At least one outgoing branch must participate, and several may proceed together.

Save this resource as `or-junction.yaml` in the directory named by `spec.elements`. Add `or-junction.yaml` to a view’s `nodes` and use `or-junction` as the ID in relationships.

Connect at least two relationships of the same kind to the junction before validating the project.

```yaml
apiVersion: archiyaml/v1
kind: OrJunction
metadata:
  name: or-junction
  title: Eligible carriers
  description: A connector combining or splitting relationships of one type where
    at least one branch applies.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/OrJunction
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
    condition: Select one or more eligible carriers
```

## Adapt the template

Choose a unique `metadata.name` and a descriptive `metadata.title`. Replace the sample owner, labels, links and `spec.properties` with project data or remove the optional fields.

```sh
archiyaml describe OrJunction
archiyaml template OrJunction --output or-junction.yaml
```

Run the commands in a scratch directory with the [CLI installed](../../installation.md#install-the-cli). The template command creates a new file and refuses to overwrite an existing one.

[Vocabulary source](../../sources.md#kind-definitions-and-provenance) · The Open Group, N221, p. 2.
