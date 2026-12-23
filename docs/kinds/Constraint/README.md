# Constraint

[All kinds](../README.md) · [YAML template](../../../src/contract/templates/motivation/Constraint.yaml) · [Resource fields](../../resources.md)

**Constraint** · ArchiMate 3.2 element · `motivation`

A boundary on architectural choices, implementation work or the way a solution can be realized.

## When to use it

Which options or conditions are ruled out?

**Related kind** · [Requirement](../Requirement/README.md) — A specific property or behavior needed from a particular system in the architecture.

## Example

Customer records must stay in the EU. This limits the regions the team can choose for storage and backups.

Save this resource as `constraint.yaml` in the directory named by `spec.elements`. Add `constraint.yaml` to a view’s `nodes` and use `constraint` as the ID in relationships.

```yaml
apiVersion: archiyaml/v1
kind: Constraint
metadata:
  name: constraint
  title: No customer data outside the EU
  description: A boundary on architectural choices, implementation work or the way
    a solution can be realized.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/Constraint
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
    scope: customer-records
    permittedRegions:
    - EU
```

## Adapt the template

Choose a unique `metadata.name` and a descriptive `metadata.title`. Replace the sample owner, labels, links and `spec.properties` with project data or remove the optional fields.

```sh
archiyaml describe Constraint
archiyaml template Constraint --output constraint.yaml
```

Run the commands in a scratch directory with the [CLI installed](../../installation.md#install-the-cli). The template command creates a new file and refuses to overwrite an existing one.

[Vocabulary source](../../sources.md#kind-definitions-and-provenance) · The Open Group, N221, p. 4.
