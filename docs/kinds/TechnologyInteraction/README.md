# Technology Interaction

[All kinds](../README.md) · [YAML template](../../../src/contract/templates/technology/TechnologyInteraction.yaml) · [Resource fields](../../resources.md)

**TechnologyInteraction** · ArchiMate 3.2 element · `technology`

An infrastructure operation performed jointly by multiple technology participants.

## When to use it

What do the infrastructure resources do together?

**Related kind** · [TechnologyCollaboration](../TechnologyCollaboration/README.md) — A combination of infrastructure participants organized to perform technology behavior together.

## Example

Primary and standby storage systems synchronously replicate blocks. Both systems participate in completing a write.

Save this resource as `technology-interaction.yaml` in the directory named by `spec.elements`. Add `technology-interaction.yaml` to a view’s `nodes` and use `technology-interaction` as the ID in relationships.

```yaml
apiVersion: archiyaml/v1
kind: TechnologyInteraction
metadata:
  name: technology-interaction
  title: Replicate blocks
  description: An infrastructure operation performed jointly by multiple technology
    participants.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/TechnologyInteraction
  tags:
  - orders
  - technology
  links:
  - title: Architecture handbook
    url: https://example.org/docs/fulfillment
spec:
  group: technology
  owner: infrastructure
  system: order-fulfillment
  lifecycle: production
  properties:
    replication: synchronous
    participants:
    - primary
    - standby
```

## Adapt the template

Choose a unique `metadata.name` and a descriptive `metadata.title`. Replace the sample owner, labels, links and `spec.properties` with project data or remove the optional fields.

```sh
archiyaml describe TechnologyInteraction
archiyaml template TechnologyInteraction --output technology-interaction.yaml
```

Run the commands in a scratch directory with the [CLI installed](../../installation.md#install-the-cli). The template command creates a new file and refuses to overwrite an existing one.

[Vocabulary source](../../sources.md#kind-definitions-and-provenance) · The Open Group, N221, p. 10.
