# Capability

[All kinds](../README.md) · [YAML template](../../../src/contract/templates/strategy/Capability.yaml) · [Resource fields](../../resources.md)

**Capability** · ArchiMate 3.2 element · `strategy`

An ability possessed by an organization, person or system that can be exercised in different ways.

## When to use it

What can this party or system do?

**Related kind** · [BusinessFunction](../BusinessFunction/README.md) — Business activities grouped by a shared criterion such as skills, resources or organizational responsibility.

## Example

The organization wants to improve its ability to manage orders from maturity level 2 to level 4. Several teams and systems contribute to that ability.

Save this resource as `capability.yaml` in the directory named by `spec.elements`. Add `capability.yaml` to a view’s `nodes` and use `capability` as the ID in relationships.

```yaml
apiVersion: archiyaml/v1
kind: Capability
metadata:
  name: capability
  title: Order management
  description: An ability possessed by an organization, person or system that can
    be exercised in different ways.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/Capability
  tags:
  - orders
  - strategy
  links:
  - title: Architecture handbook
    url: https://example.org/docs/fulfillment
spec:
  group: strategy
  owner: strategy-team
  system: order-fulfillment
  lifecycle: production
  properties:
    currentMaturity: 2
    targetMaturity: 4
```

## Adapt the template

Choose a unique `metadata.name` and a descriptive `metadata.title`. Replace the sample owner, labels, links and `spec.properties` with project data or remove the optional fields.

```sh
archiyaml describe Capability
archiyaml template Capability --output capability.yaml
```

Run the commands in a scratch directory with the [CLI installed](../../installation.md#install-the-cli). The template command creates a new file and refuses to overwrite an existing one.

[Vocabulary source](../../sources.md#kind-definitions-and-provenance) · The Open Group, N221, p. 5.
