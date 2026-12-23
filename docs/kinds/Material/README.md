# Material

[All kinds](../README.md) · [YAML template](../../../src/contract/templates/physical/Material.yaml) · [Resource fields](../../resources.md)

**Material** · ArchiMate 3.2 element · `physical`

Physical matter or energy that can be handled, transferred or transformed.

## When to use it

What substance or energy is handled?

**Related kind** · [Equipment](../Equipment/README.md) — A machine, tool or instrument used to handle, transform, move or store physical materials.

## Example

The depot consumes packing paper measured in kilograms. Its recycled content is a property of the material.

Save this resource as `material.yaml` in the directory named by `spec.elements`. Add `material.yaml` to a view’s `nodes` and use `material` as the ID in relationships.

```yaml
apiVersion: archiyaml/v1
kind: Material
metadata:
  name: material
  title: Packing paper
  description: Physical matter or energy that can be handled, transferred or transformed.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/Material
  tags:
  - orders
  - physical
  links:
  - title: Architecture handbook
    url: https://example.org/docs/fulfillment
spec:
  group: physical
  owner: depot-operations
  system: order-fulfillment
  lifecycle: production
  properties:
    unit: kg
    recycledPercent: 80
```

## Adapt the template

Choose a unique `metadata.name` and a descriptive `metadata.title`. Replace the sample owner, labels, links and `spec.properties` with project data or remove the optional fields.

```sh
archiyaml describe Material
archiyaml template Material --output material.yaml
```

Run the commands in a scratch directory with the [CLI installed](../../installation.md#install-the-cli). The template command creates a new file and refuses to overwrite an existing one.

[Vocabulary source](../../sources.md#kind-definitions-and-provenance) · The Open Group, N221, p. 11.
