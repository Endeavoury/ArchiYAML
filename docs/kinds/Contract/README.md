# Contract

[All kinds](../README.md) · [YAML template](../../../src/contract/templates/business/Contract.yaml) · [Resource fields](../../resources.md)

**Contract** · ArchiMate 3.2 element · `business`

An agreement defining provider and consumer obligations, rights and terms of interaction for an offering.

## When to use it

What terms govern the offering?

**Related kind** · [Product](../Product/README.md) — A bundle of services or other business items offered together to a customer under agreed terms.

## Example

A carrier agreement sets a 12-month renewal period and a 30-day notice period. Use it to capture the terms governing delivery.

Save this resource as `contract.yaml` in the directory named by `spec.elements`. Add `contract.yaml` to a view’s `nodes` and use `contract` as the ID in relationships.

```yaml
apiVersion: archiyaml/v1
kind: Contract
metadata:
  name: contract
  title: Carrier agreement
  description: An agreement defining provider and consumer obligations, rights and
    terms of interaction for an offering.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/Contract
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
    renewalMonths: 12
    noticeDays: 30
```

## Adapt the template

Choose a unique `metadata.name` and a descriptive `metadata.title`. Replace the sample owner, labels, links and `spec.properties` with project data or remove the optional fields.

```sh
archiyaml describe Contract
archiyaml template Contract --output contract.yaml
```

Run the commands in a scratch directory with the [CLI installed](../../installation.md#install-the-cli). The template command creates a new file and refuses to overwrite an existing one.

[Vocabulary source](../../sources.md#kind-definitions-and-provenance) · The Open Group, N221, p. 7.
