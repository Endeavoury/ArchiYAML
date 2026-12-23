# Application Event

[All kinds](../README.md) · [YAML template](../../../src/contract/templates/application/ApplicationEvent.yaml) · [Resource fields](../../resources.md)

**ApplicationEvent** · ArchiMate 3.2 element · `application`

A transition in application state that can be observed or acted upon.

## When to use it

What changed in the application?

**Related kind** · [BusinessEvent](../BusinessEvent/README.md) — A change in a business situation that matters to the organization.

## Example

Saving a shipment publishes a notification on `shipments.saved`. Subscribers can react to the saved state.

Save this resource as `application-event.yaml` in the directory named by `spec.elements`. Add `application-event.yaml` to a view’s `nodes` and use `application-event` as the ID in relationships.

```yaml
apiVersion: archiyaml/v1
kind: ApplicationEvent
metadata:
  name: application-event
  title: Shipment saved
  description: A transition in application state that can be observed or acted upon.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/ApplicationEvent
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
    topic: shipments.saved
    schemaVersion: 1
```

## Adapt the template

Choose a unique `metadata.name` and a descriptive `metadata.title`. Replace the sample owner, labels, links and `spec.properties` with project data or remove the optional fields.

```sh
archiyaml describe ApplicationEvent
archiyaml template ApplicationEvent --output application-event.yaml
```

Run the commands in a scratch directory with the [CLI installed](../../installation.md#install-the-cli). The template command creates a new file and refuses to overwrite an existing one.

[Vocabulary source](../../sources.md#kind-definitions-and-provenance) · The Open Group, N221, p. 8.
