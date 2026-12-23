# Business Collaboration

[All kinds](../README.md) · [YAML template](../../../src/contract/templates/business/BusinessCollaboration.yaml) · [Resource fields](../../resources.md)

**BusinessCollaboration** · ArchiMate 3.2 element · `business`

Two or more business participants organized to perform behavior together.

## When to use it

Which parties form the working partnership?

**Related kind** · [BusinessInteraction](../BusinessInteraction/README.md) — Business behavior carried out jointly by multiple actors, roles or collaborations.

## Example

The depot and a carrier form an alliance for joint dispatch. Model the alliance when it acts as a participant in its own right.

Save this resource as `business-collaboration.yaml` in the directory named by `spec.elements`. Add `business-collaboration.yaml` to a view’s `nodes` and use `business-collaboration` as the ID in relationships.

```yaml
apiVersion: archiyaml/v1
kind: BusinessCollaboration
metadata:
  name: business-collaboration
  title: Carrier alliance
  description: Two or more business participants organized to perform behavior together.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/BusinessCollaboration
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
    - depot
    - carrier
    agreement: joint-dispatch
```

## Adapt the template

Choose a unique `metadata.name` and a descriptive `metadata.title`. Replace the sample owner, labels, links and `spec.properties` with project data or remove the optional fields.

```sh
archiyaml describe BusinessCollaboration
archiyaml template BusinessCollaboration --output business-collaboration.yaml
```

Run the commands in a scratch directory with the [CLI installed](../../installation.md#install-the-cli). The template command creates a new file and refuses to overwrite an existing one.

[Vocabulary source](../../sources.md#kind-definitions-and-provenance) · The Open Group, N221, p. 6.
