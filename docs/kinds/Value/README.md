# Value

[All kinds](../README.md) · [YAML template](../../../src/contract/templates/motivation/Value.yaml) · [Resource fields](../../resources.md)

**Value** · ArchiMate 3.2 element · `motivation`

The worth or usefulness that a party attributes to a concept in context.

## When to use it

Why is this result valuable to its recipient?

**Related kind** · [Outcome](../Outcome/README.md) — A consequence or result of a situation, decision or action, whether intended or incidental.

## Example

A customer gains peace of mind by seeing the latest shipment status. A satisfaction score helps the team assess that benefit.

Save this resource as `value.yaml` in the directory named by `spec.elements`. Add `value.yaml` to a view’s `nodes` and use `value` as the ID in relationships.

```yaml
apiVersion: archiyaml/v1
kind: Value
metadata:
  name: value
  title: Peace of mind
  description: The worth or usefulness that a party attributes to a concept in context.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/Value
  tags:
  - orders
  - motivation
  links:
  - title: Architecture handbook
    url: https://example.org/docs/fulfillment
spec:
  group: motivation
  owner: portfolio-office
  system: order-fulfillment
  lifecycle: production
  properties:
    beneficiary: customer
    indicator: satisfaction-score
```

## Adapt the template

Choose a unique `metadata.name` and a descriptive `metadata.title`. Replace the sample owner, labels, links and `spec.properties` with project data or remove the optional fields.

```sh
archiyaml describe Value
archiyaml template Value --output value.yaml
```

Run the commands in a scratch directory with the [CLI installed](../../installation.md#install-the-cli). The template command creates a new file and refuses to overwrite an existing one.

[Vocabulary source](../../sources.md#kind-definitions-and-provenance) · The Open Group, N221, p. 4.
