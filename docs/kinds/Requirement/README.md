# Requirement

[All kinds](../README.md) · [YAML template](../../../src/contract/templates/motivation/Requirement.yaml) · [Resource fields](../../resources.md)

**Requirement** · ArchiMate 3.2 element · `motivation`

A specific property or behavior needed from a particular system in the architecture.

## When to use it

What must this system provide or satisfy?

**Related kind** · [Principle](../Principle/README.md) — A general expectation that guides design decisions across systems in a defined context.

## Example

Customers must receive a notification within five minutes of dispatch. A test can compare the dispatch and notification timestamps.

Save this resource as `requirement.yaml` in the directory named by `spec.elements`. Add `requirement.yaml` to a view’s `nodes` and use `requirement` as the ID in relationships.

```yaml
apiVersion: archiyaml/v1
kind: Requirement
metadata:
  name: requirement
  title: Send dispatch notifications
  description: A specific property or behavior needed from a particular system in
    the architecture.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/Requirement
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
    priority: must
    acceptance: Notify the customer within five minutes
```

## Adapt the template

Choose a unique `metadata.name` and a descriptive `metadata.title`. Replace the sample owner, labels, links and `spec.properties` with project data or remove the optional fields.

```sh
archiyaml describe Requirement
archiyaml template Requirement --output requirement.yaml
```

Run the commands in a scratch directory with the [CLI installed](../../installation.md#install-the-cli). The template command creates a new file and refuses to overwrite an existing one.

[Vocabulary source](../../sources.md#kind-definitions-and-provenance) · The Open Group, N221, p. 4.
