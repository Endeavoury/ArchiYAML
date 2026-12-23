# Business Interaction

[All kinds](../README.md) · [YAML template](../../../src/contract/templates/business/BusinessInteraction.yaml) · [Resource fields](../../resources.md)

**BusinessInteraction** · ArchiMate 3.2 element · `business`

Business behavior carried out jointly by multiple actors, roles or collaborations.

## When to use it

What do the business participants do together?

**Related kind** · [BusinessCollaboration](../BusinessCollaboration/README.md) — Two or more business participants organized to perform behavior together.

## Example

A customer and a dispatcher negotiate a delivery slot. Both contribute to the agreement on a confirmed time.

Save this resource as `business-interaction.yaml` in the directory named by `spec.elements`. Add `business-interaction.yaml` to a view’s `nodes` and use `business-interaction` as the ID in relationships.

```yaml
apiVersion: archiyaml/v1
kind: BusinessInteraction
metadata:
  name: business-interaction
  title: Negotiate delivery slot
  description: Business behavior carried out jointly by multiple actors, roles or
    collaborations.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/BusinessInteraction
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
    participants:
    - customer
    - dispatcher
    result: confirmed-slot
```

## Adapt the template

Choose a unique `metadata.name` and a descriptive `metadata.title`. Replace the sample owner, labels, links and `spec.properties` with project data or remove the optional fields.

```sh
archiyaml describe BusinessInteraction
archiyaml template BusinessInteraction --output business-interaction.yaml
```

Run the commands in a scratch directory with the [CLI installed](../../installation.md#install-the-cli). The template command creates a new file and refuses to overwrite an existing one.

[Vocabulary source](../../sources.md#kind-definitions-and-provenance) · The Open Group, N221, p. 7.
