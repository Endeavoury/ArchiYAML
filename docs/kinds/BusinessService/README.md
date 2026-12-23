# Business Service

[All kinds](../README.md) · [YAML template](../../../src/contract/templates/business/BusinessService.yaml) · [Resource fields](../../resources.md)

**BusinessService** · ArchiMate 3.2 element · `business`

Defined business behavior made available by an actor, role or collaboration to its environment.

## When to use it

What business behavior can a consumer request or receive?

**Related kind** · [BusinessInterface](../BusinessInterface/README.md) — A channel or contact point through which consumers reach a business service.

## Example

The carrier offers home delivery to households on weekdays. Customers use the service without needing to know how routes are planned.

Save this resource as `business-service.yaml` in the directory named by `spec.elements`. Add `business-service.yaml` to a view’s `nodes` and use `business-service` as the ID in relationships.

```yaml
apiVersion: archiyaml/v1
kind: BusinessService
metadata:
  name: business-service
  title: Home delivery
  description: Defined business behavior made available by an actor, role or collaboration
    to its environment.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/BusinessService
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
    customers:
    - households
    serviceWindow: weekdays
```

## Adapt the template

Choose a unique `metadata.name` and a descriptive `metadata.title`. Replace the sample owner, labels, links and `spec.properties` with project data or remove the optional fields.

```sh
archiyaml describe BusinessService
archiyaml template BusinessService --output business-service.yaml
```

Run the commands in a scratch directory with the [CLI installed](../../installation.md#install-the-cli). The template command creates a new file and refuses to overwrite an existing one.

[Vocabulary source](../../sources.md#kind-definitions-and-provenance) · The Open Group, N221, p. 7.
