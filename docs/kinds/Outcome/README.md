# Outcome

[All kinds](../README.md) · [YAML template](../../../src/contract/templates/motivation/Outcome.yaml) · [Resource fields](../../resources.md)

**Outcome** · ArchiMate 3.2 element · `motivation`

A consequence or result of a situation, decision or action, whether intended or incidental.

## When to use it

What effect would we expect or observe?

**Related kind** · [Goal](../Goal/README.md) — A direction or future state that stakeholders want the organization to pursue.

## Example

In the third quarter of 2026, 96% of orders arrived within two days. The observation period makes the result comparable with the delivery goal.

Save this resource as `outcome.yaml` in the directory named by `spec.elements`. Add `outcome.yaml` to a view’s `nodes` and use `outcome` as the ID in relationships.

```yaml
apiVersion: archiyaml/v1
kind: Outcome
metadata:
  name: outcome
  title: Orders delivered within two days
  description: A consequence or result of a situation, decision or action, whether
    intended or incidental.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/Outcome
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
    observedPercent: 96
    period: 2026-Q3
```

## Adapt the template

Choose a unique `metadata.name` and a descriptive `metadata.title`. Replace the sample owner, labels, links and `spec.properties` with project data or remove the optional fields.

```sh
archiyaml describe Outcome
archiyaml template Outcome --output outcome.yaml
```

Run the commands in a scratch directory with the [CLI installed](../../installation.md#install-the-cli). The template command creates a new file and refuses to overwrite an existing one.

[Vocabulary source](../../sources.md#kind-definitions-and-provenance) · The Open Group, N221, p. 3.
