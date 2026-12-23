# Resource

[All kinds](../README.md) · [YAML template](../../../src/contract/templates/strategy/Resource.yaml) · [Resource fields](../../resources.md)

**Resource** · ArchiMate 3.2 element · `strategy`

An asset a person or organization controls and can put to use in pursuit of a strategy.

## When to use it

What do we have available to use?

**Related kind** · [Capability](../Capability/README.md) — An ability possessed by an organization, person or system that can be exercised in different ways.

## Example

The carrier has 24 vehicles available on weekdays. Dispatch planners can allocate that fleet to different delivery routes.

Save this resource as `resource.yaml` in the directory named by `spec.elements`. Add `resource.yaml` to a view’s `nodes` and use `resource` as the ID in relationships.

```yaml
apiVersion: archiyaml/v1
kind: Resource
metadata:
  name: resource
  title: Carrier fleet
  description: An asset a person or organization controls and can put to use in pursuit
    of a strategy.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/Resource
  tags:
  - orders
  - strategy
  links:
  - title: Architecture handbook
    url: https://example.org/docs/fulfillment
spec:
  group: strategy
  owner: strategy-team
  system: order-fulfillment
  lifecycle: production
  properties:
    vehicles: 24
    availability: weekdays
```

## Adapt the template

Choose a unique `metadata.name` and a descriptive `metadata.title`. Replace the sample owner, labels, links and `spec.properties` with project data or remove the optional fields.

```sh
archiyaml describe Resource
archiyaml template Resource --output resource.yaml
```

Run the commands in a scratch directory with the [CLI installed](../../installation.md#install-the-cli). The template command creates a new file and refuses to overwrite an existing one.

[Vocabulary source](../../sources.md#kind-definitions-and-provenance) · The Open Group, N221, p. 5.
