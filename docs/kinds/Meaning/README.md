# Meaning

[All kinds](../README.md) · [YAML template](../../../src/contract/templates/motivation/Meaning.yaml) · [Resource fields](../../resources.md)

**Meaning** · ArchiMate 3.2 element · `motivation`

The interpretation or knowledge attached to a concept within a particular context.

## When to use it

What does this term signify to this audience?

**Related kind** · [Value](../Value/README.md) — The worth or usefulness that a party attributes to a concept in context.

## Example

The depot uses SHIPPED to mean that the carrier accepted the parcel. Printing a label alone leaves the order at its previous status.

Save this resource as `meaning.yaml` in the directory named by `spec.elements`. Add `meaning.yaml` to a view’s `nodes` and use `meaning` as the ID in relationships.

```yaml
apiVersion: archiyaml/v1
kind: Meaning
metadata:
  name: meaning
  title: Shipped means carrier accepted
  description: The interpretation or knowledge attached to a concept within a particular
    context.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/Meaning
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
    context: order-status
    code: SHIPPED
```

## Adapt the template

Choose a unique `metadata.name` and a descriptive `metadata.title`. Replace the sample owner, labels, links and `spec.properties` with project data or remove the optional fields.

```sh
archiyaml describe Meaning
archiyaml template Meaning --output meaning.yaml
```

Run the commands in a scratch directory with the [CLI installed](../../installation.md#install-the-cli). The template command creates a new file and refuses to overwrite an existing one.

[Vocabulary source](../../sources.md#kind-definitions-and-provenance) · The Open Group, N221, p. 4.
