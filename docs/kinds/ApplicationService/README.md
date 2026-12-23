# Application Service

[All kinds](../README.md) · [YAML template](../../../src/contract/templates/application/ApplicationService.yaml) · [Resource fields](../../resources.md)

**ApplicationService** · ArchiMate 3.2 element · `application`

Defined application behavior made available to consumers independently of the component that implements it or the interface used to reach it.

## When to use it

What functionality can a user or another system consume?

**Related kind** · [ApplicationInterface](../ApplicationInterface/README.md) — A point where users, other applications or nodes can access application services.

## Example

Order tracking lets callers request shipment status. The team describes the service with availability and response-time targets.

Save this resource as `application-service.yaml` in the directory named by `spec.elements`. Add `application-service.yaml` to a view’s `nodes` and use `application-service` as the ID in relationships.

```yaml
apiVersion: archiyaml/v1
kind: ApplicationService
metadata:
  name: application-service
  title: Order tracking
  description: Defined application behavior made available to consumers independently
    of the component that implements it or the interface used to reach it.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/ApplicationService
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
    availabilityPercent: 99.9
    latencyP95Ms: 250
    supportWindow: 24x7
```

## Adapt the template

Choose a unique `metadata.name` and a descriptive `metadata.title`. Replace the sample owner, labels, links and `spec.properties` with project data or remove the optional fields.

```sh
archiyaml describe ApplicationService
archiyaml template ApplicationService --output application-service.yaml
```

Run the commands in a scratch directory with the [CLI installed](../../installation.md#install-the-cli). The template command creates a new file and refuses to overwrite an existing one.

[Vocabulary source](../../sources.md#kind-definitions-and-provenance) · The Open Group, N221, p. 8.
