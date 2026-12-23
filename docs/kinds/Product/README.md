# Product

[All kinds](../README.md) · [YAML template](../../../src/contract/templates/business/Product.yaml) · [Resource fields](../../resources.md)

**Product** · ArchiMate 3.2 element · `business`

A bundle of services or other business items offered together to a customer under agreed terms.

## When to use it

What does the customer obtain as one offering?

**Related kind** · [BusinessService](../BusinessService/README.md) — Defined business behavior made available by an actor, role or collaboration to its environment.

## Example

A retailer sells express delivery as a monthly subscription. The subscription combines delivery services and the terms customers accept.

Save this resource as `product.yaml` in the directory named by `spec.elements`. Add `product.yaml` to a view’s `nodes` and use `product` as the ID in relationships.

```yaml
apiVersion: archiyaml/v1
kind: Product
metadata:
  name: product
  title: Express delivery subscription
  description: A bundle of services or other business items offered together to a
    customer under agreed terms.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/Product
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
    market: retail
    billingCycle: monthly
```

## Adapt the template

Choose a unique `metadata.name` and a descriptive `metadata.title`. Replace the sample owner, labels, links and `spec.properties` with project data or remove the optional fields.

```sh
archiyaml describe Product
archiyaml template Product --output product.yaml
```

Run the commands in a scratch directory with the [CLI installed](../../installation.md#install-the-cli). The template command creates a new file and refuses to overwrite an existing one.

[Vocabulary source](../../sources.md#kind-definitions-and-provenance) · The Open Group, N221, p. 7.
