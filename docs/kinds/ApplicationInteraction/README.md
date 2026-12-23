# Application Interaction

[All kinds](../README.md) · [YAML template](../../../src/contract/templates/application/ApplicationInteraction.yaml) · [Resource fields](../../resources.md)

**ApplicationInteraction** · ArchiMate 3.2 element · `application`

A unit of behavior that two or more application components perform together.

## When to use it

What exchange or operation do the components perform jointly?

**Related kind** · [ApplicationCollaboration](../ApplicationCollaboration/README.md) — A combination of application participants that cooperate to carry out shared application behavior.

## Example

Depot and carrier applications exchange shipment manifests over AMQP. The interaction describes the exchange performed jointly by both systems.

Save this resource as `application-interaction.yaml` in the directory named by `spec.elements`. Add `application-interaction.yaml` to a view’s `nodes` and use `application-interaction` as the ID in relationships.

```yaml
apiVersion: archiyaml/v1
kind: ApplicationInteraction
metadata:
  name: application-interaction
  title: Exchange manifests
  description: A unit of behavior that two or more application components perform
    together.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/ApplicationInteraction
  tags:
  - orders
  - application
  links:
  - title: Architecture handbook
    url: https://example.org/docs/fulfillment
spec:
  group: application
  owner: order-platform
  system: order-fulfillment
  lifecycle: production
  properties:
    participants:
    - depot
    - carrier
    transport: AMQP
```

## Adapt the template

Choose a unique `metadata.name` and a descriptive `metadata.title`. Replace the sample owner, labels, links and `spec.properties` with project data or remove the optional fields.

```sh
archiyaml describe ApplicationInteraction
archiyaml template ApplicationInteraction --output application-interaction.yaml
```

Run the commands in a scratch directory with the [CLI installed](../../installation.md#install-the-cli). The template command creates a new file and refuses to overwrite an existing one.

[Vocabulary source](../../sources.md#kind-definitions-and-provenance) · The Open Group, N221, p. 8.
