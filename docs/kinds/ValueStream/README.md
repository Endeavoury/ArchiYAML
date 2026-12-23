# Value Stream

[All kinds](../README.md) · [YAML template](../../../src/contract/templates/strategy/ValueStream.yaml) · [Resource fields](../../resources.md)

**ValueStream** · ArchiMate 3.2 element · `strategy`

A progression of activities whose combined result delivers value to a customer or other stakeholder.

## When to use it

Through which stages is value created for the recipient?

**Related kind** · [BusinessProcess](../BusinessProcess/README.md) — An ordered set of business activities organized around producing a particular business result.

## Example

Capture, fulfillment and invoicing carry an order from purchase to payment. Use the stages to discuss where the buyer receives value.

Save this resource as `value-stream.yaml` in the directory named by `spec.elements`. Add `value-stream.yaml` to a view’s `nodes` and use `value-stream` as the ID in relationships.

```yaml
apiVersion: archiyaml/v1
kind: ValueStream
metadata:
  name: value-stream
  title: Order to cash
  description: A progression of activities whose combined result delivers value to
    a customer or other stakeholder.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/ValueStream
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
    stages:
    - capture
    - fulfill
    - invoice
    beneficiary: buyer
```

## Adapt the template

Choose a unique `metadata.name` and a descriptive `metadata.title`. Replace the sample owner, labels, links and `spec.properties` with project data or remove the optional fields.

```sh
archiyaml describe ValueStream
archiyaml template ValueStream --output value-stream.yaml
```

Run the commands in a scratch directory with the [CLI installed](../../installation.md#install-the-cli). The template command creates a new file and refuses to overwrite an existing one.

[Vocabulary source](../../sources.md#kind-definitions-and-provenance) · The Open Group, N221, p. 5.
