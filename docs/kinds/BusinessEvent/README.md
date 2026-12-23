# Business Event

[All kinds](../README.md) · [YAML template](../../../src/contract/templates/business/BusinessEvent.yaml) · [Resource fields](../../resources.md)

**BusinessEvent** · ArchiMate 3.2 element · `business`

A change in a business situation that matters to the organization.

## When to use it

What business fact just became true?

**Related kind** · [BusinessProcess](../BusinessProcess/README.md) — An ordered set of business activities organized around producing a particular business result.

## Example

Sales records that an order has arrived. This occurrence can trigger the fulfillment process.

Save this resource as `business-event.yaml` in the directory named by `spec.elements`. Add `business-event.yaml` to a view’s `nodes` and use `business-event` as the ID in relationships.

```yaml
apiVersion: archiyaml/v1
kind: BusinessEvent
metadata:
  name: business-event
  title: Order received
  description: A change in a business situation that matters to the organization.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/BusinessEvent
  tags:
  - orders
  - business
  links:
  - title: Architecture handbook
    url: https://example.org/docs/fulfillment
spec:
  group: business
  owner: fulfillment-operations
  system: order-fulfillment
  lifecycle: production
  properties:
    publisher: sales
    eventCode: ORDER_RECEIVED
```

## Adapt the template

Choose a unique `metadata.name` and a descriptive `metadata.title`. Replace the sample owner, labels, links and `spec.properties` with project data or remove the optional fields.

```sh
archiyaml describe BusinessEvent
archiyaml template BusinessEvent --output business-event.yaml
```

Run the commands in a scratch directory with the [CLI installed](../../installation.md#install-the-cli). The template command creates a new file and refuses to overwrite an existing one.

[Vocabulary source](../../sources.md#kind-definitions-and-provenance) · The Open Group, N221, p. 7.
