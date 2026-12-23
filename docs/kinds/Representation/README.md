# Representation

[All kinds](../README.md) · [YAML template](../../../src/contract/templates/business/Representation.yaml) · [Resource fields](../../resources.md)

**Representation** · ArchiMate 3.2 element · `business`

A form in which information about a business object can be perceived by a person.

## When to use it

How is the business information presented to someone?

**Related kind** · [BusinessObject](../BusinessObject/README.md) — A concept in the business domain that participants reason about or act upon.

## Example

An A5 receipt presents order details to the customer. The PDF specifies how those details appear on paper.

Save this resource as `representation.yaml` in the directory named by `spec.elements`. Add `representation.yaml` to a view’s `nodes` and use `representation` as the ID in relationships.

```yaml
apiVersion: archiyaml/v1
kind: Representation
metadata:
  name: representation
  title: Printed receipt
  description: A form in which information about a business object can be perceived
    by a person.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/Representation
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
    mediaType: application/pdf
    paperSize: A5
```

## Adapt the template

Choose a unique `metadata.name` and a descriptive `metadata.title`. Replace the sample owner, labels, links and `spec.properties` with project data or remove the optional fields.

```sh
archiyaml describe Representation
archiyaml template Representation --output representation.yaml
```

Run the commands in a scratch directory with the [CLI installed](../../installation.md#install-the-cli). The template command creates a new file and refuses to overwrite an existing one.

[Vocabulary source](../../sources.md#kind-definitions-and-provenance) · The Open Group, N221, p. 7.
