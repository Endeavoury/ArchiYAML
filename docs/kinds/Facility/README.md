# Facility

[All kinds](../README.md) · [YAML template](../../../src/contract/templates/physical/Facility.yaml) · [Resource fields](../../resources.md)

**Facility** · ArchiMate 3.2 element · `physical`

A physical structure or environment in which resources or activities can be situated.

## When to use it

What physical structure accommodates the operation?

**Related kind** · [Location](../Location/README.md) — A conceptual or physical position where structures are situated or behavior occurs.

## Example

The distribution center provides 8,500 square meters of space and 12 loading bays for handling shipments.

Save this resource as `facility.yaml` in the directory named by `spec.elements`. Add `facility.yaml` to a view’s `nodes` and use `facility` as the ID in relationships.

```yaml
apiVersion: archiyaml/v1
kind: Facility
metadata:
  name: facility
  title: Distribution center
  description: A physical structure or environment in which resources or activities
    can be situated.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/Facility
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
    floorAreaM2: 8500
    loadingBays: 12
```

## Adapt the template

Choose a unique `metadata.name` and a descriptive `metadata.title`. Replace the sample owner, labels, links and `spec.properties` with project data or remove the optional fields.

```sh
archiyaml describe Facility
archiyaml template Facility --output facility.yaml
```

Run the commands in a scratch directory with the [CLI installed](../../installation.md#install-the-cli). The template command creates a new file and refuses to overwrite an existing one.

[Vocabulary source](../../sources.md#kind-definitions-and-provenance) · The Open Group, N221, p. 11.
