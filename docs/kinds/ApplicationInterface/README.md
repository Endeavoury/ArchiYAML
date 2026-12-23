# Application Interface

[All kinds](../README.md) · [YAML template](../../../src/contract/templates/application/ApplicationInterface.yaml) · [Resource fields](../../resources.md)

**ApplicationInterface** · ArchiMate 3.2 element · `application`

A point where users, other applications or nodes can access application services.

## When to use it

Through which API, screen or endpoint is functionality reached?

**Related kind** · [ApplicationService](../ApplicationService/README.md) — Defined application behavior made available to consumers independently of the component that implements it or the interface used to reach it.

## Example

Clients reach tracking through an HTTPS endpoint at `/v1/shipments`. An OpenAPI description defines how to call it.

Save this resource as `application-interface.yaml` in the directory named by `spec.elements`. Add `application-interface.yaml` to a view’s `nodes` and use `application-interface` as the ID in relationships.

```yaml
apiVersion: archiyaml/v1
kind: ApplicationInterface
metadata:
  name: application-interface
  title: Tracking API
  description: A point where users, other applications or nodes can access application
    services.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/ApplicationInterface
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
    protocol: HTTPS
    specification: OpenAPI
    path: /v1/shipments
```

## Adapt the template

Choose a unique `metadata.name` and a descriptive `metadata.title`. Replace the sample owner, labels, links and `spec.properties` with project data or remove the optional fields.

```sh
archiyaml describe ApplicationInterface
archiyaml template ApplicationInterface --output application-interface.yaml
```

Run the commands in a scratch directory with the [CLI installed](../../installation.md#install-the-cli). The template command creates a new file and refuses to overwrite an existing one.

[Vocabulary source](../../sources.md#kind-definitions-and-provenance) · The Open Group, N221, p. 8.
