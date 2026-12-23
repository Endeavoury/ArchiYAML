# Grouping

[All kinds](../README.md) · [YAML template](../../../src/contract/templates/composite/Grouping.yaml) · [Resource fields](../../resources.md)

**Grouping** · ArchiMate 3.2 element · `composite`

A collection of concepts that share a chosen characteristic and are treated together.

## When to use it

What concepts belong together for this analysis?

**Related kind** · [BusinessCollaboration](../BusinessCollaboration/README.md) — Two or more business participants organized to perform behavior together.

## Example

The dispatch domain collects concepts under shared responsibility. A process, a role and an application can belong to the same group.

Save this resource as `grouping.yaml` in the directory named by `spec.elements`. Add `grouping.yaml` to a view’s `nodes` and use `grouping` as the ID in relationships.

```yaml
apiVersion: archiyaml/v1
kind: Grouping
metadata:
  name: grouping
  title: Dispatch domain
  description: A collection of concepts that share a chosen characteristic and are
    treated together.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/Grouping
  tags:
  - orders
  - composite
  links:
  - title: Architecture handbook
    url: https://example.org/docs/fulfillment
spec:
  group: composite
  owner: enterprise-architecture
  system: order-fulfillment
  lifecycle: production
  properties:
    criterion: shared-responsibility
    scope: dispatch
```

## Adapt the template

Choose a unique `metadata.name` and a descriptive `metadata.title`. Replace the sample owner, labels, links and `spec.properties` with project data or remove the optional fields.

```sh
archiyaml describe Grouping
archiyaml template Grouping --output grouping.yaml
```

Run the commands in a scratch directory with the [CLI installed](../../installation.md#install-the-cli). The template command creates a new file and refuses to overwrite an existing one.

[Vocabulary source](../../sources.md#kind-definitions-and-provenance) · The Open Group, N221, p. 13.
