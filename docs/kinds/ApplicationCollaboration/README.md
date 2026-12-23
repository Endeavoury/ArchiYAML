# Application Collaboration

[All kinds](../README.md) · [YAML template](../../../src/contract/templates/application/ApplicationCollaboration.yaml) · [Resource fields](../../resources.md)

**ApplicationCollaboration** · ArchiMate 3.2 element · `application`

A combination of application participants that cooperate to carry out shared application behavior.

## When to use it

Which application components work as a unit?

**Related kind** · [ApplicationInteraction](../ApplicationInteraction/README.md) — A unit of behavior that two or more application components perform together.

## Example

The orders and dispatch applications cooperate through asynchronous integration. Model them together when assigning responsibility for joint behavior.

Save this resource as `application-collaboration.yaml` in the directory named by `spec.elements`. Add `application-collaboration.yaml` to a view’s `nodes` and use `application-collaboration` as the ID in relationships.

```yaml
apiVersion: archiyaml/v1
kind: ApplicationCollaboration
metadata:
  name: application-collaboration
  title: Dispatch integration
  description: A combination of application participants that cooperate to carry out
    shared application behavior.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/ApplicationCollaboration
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
    integrationStyle: asynchronous
    participants:
    - orders
    - dispatch
```

## Adapt the template

Choose a unique `metadata.name` and a descriptive `metadata.title`. Replace the sample owner, labels, links and `spec.properties` with project data or remove the optional fields.

```sh
archiyaml describe ApplicationCollaboration
archiyaml template ApplicationCollaboration --output application-collaboration.yaml
```

Run the commands in a scratch directory with the [CLI installed](../../installation.md#install-the-cli). The template command creates a new file and refuses to overwrite an existing one.

[Vocabulary source](../../sources.md#kind-definitions-and-provenance) · The Open Group, N221, p. 8.
