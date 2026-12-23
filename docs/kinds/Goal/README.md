# Goal

[All kinds](../README.md) · [YAML template](../../../src/contract/templates/motivation/Goal.yaml) · [Resource fields](../../resources.md)

**Goal** · ArchiMate 3.2 element · `motivation`

A direction or future state that stakeholders want the organization to pursue.

## When to use it

What should the organization achieve?

**Related kind** · [Outcome](../Outcome/README.md) — A consequence or result of a situation, decision or action, whether intended or incidental.

## Example

The delivery team aims to reduce delivery time to 48 hours. Use the target to judge the results of a future change.

Save this resource as `goal.yaml` in the directory named by `spec.elements`. Add `goal.yaml` to a view’s `nodes` and use `goal` as the ID in relationships.

```yaml
apiVersion: archiyaml/v1
kind: Goal
metadata:
  name: goal
  title: Faster delivery
  description: A direction or future state that stakeholders want the organization
    to pursue.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/Goal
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
    measure: delivery-hours
    target: 48
```

## Adapt the template

Choose a unique `metadata.name` and a descriptive `metadata.title`. Replace the sample owner, labels, links and `spec.properties` with project data or remove the optional fields.

```sh
archiyaml describe Goal
archiyaml template Goal --output goal.yaml
```

Run the commands in a scratch directory with the [CLI installed](../../installation.md#install-the-cli). The template command creates a new file and refuses to overwrite an existing one.

[Vocabulary source](../../sources.md#kind-definitions-and-provenance) · The Open Group, N221, p. 3.
