# Stakeholder

[All kinds](../README.md) · [YAML template](../../../src/contract/templates/motivation/Stakeholder.yaml) · [Resource fields](../../resources.md)

**Stakeholder** · ArchiMate 3.2 element · `motivation`

An interest represented by a person, team or organization affected by architectural choices.

## When to use it

Whose concerns should guide the change?

**Related kind** · [BusinessActor](../BusinessActor/README.md) — A person, organizational unit or other business entity able to carry out business behavior.

## Example

The operations director reviews delivery times and unit costs each month. Model the director here to capture whose concerns the dispatch redesign must address.

Save this resource as `stakeholder.yaml` in the directory named by `spec.elements`. Add `stakeholder.yaml` to a view’s `nodes` and use `stakeholder` as the ID in relationships.

```yaml
apiVersion: archiyaml/v1
kind: Stakeholder
metadata:
  name: stakeholder
  title: Operations director
  description: An interest represented by a person, team or organization affected
    by architectural choices.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/Stakeholder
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
    concerns:
    - delivery time
    - unit cost
    reviewCadence: monthly
```

## Adapt the template

Choose a unique `metadata.name` and a descriptive `metadata.title`. Replace the sample owner, labels, links and `spec.properties` with project data or remove the optional fields.

```sh
archiyaml describe Stakeholder
archiyaml template Stakeholder --output stakeholder.yaml
```

Run the commands in a scratch directory with the [CLI installed](../../installation.md#install-the-cli). The template command creates a new file and refuses to overwrite an existing one.

[Vocabulary source](../../sources.md#kind-definitions-and-provenance) · The Open Group, N221, p. 3.
