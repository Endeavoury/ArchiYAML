# Application Component

[All kinds](../README.md) · [YAML template](../../../src/contract/templates/application/ApplicationComponent.yaml) · [Resource fields](../../resources.md)

**ApplicationComponent** · ArchiMate 3.2 element · `application`

A replaceable software module that packages application functionality along implementation boundaries.

## When to use it

Which software unit implements this behavior?

**Related kind** · [ApplicationFunction](../ApplicationFunction/README.md) — Automated behavior performed by an application component to carry out a responsibility.

## Example

The tracking backend is a Python application maintained in its own repository. It encapsulates the software that handles tracking requests.

Save this resource as `application-component.yaml` in the directory named by `spec.elements`. Add `application-component.yaml` to a view’s `nodes` and use `application-component` as the ID in relationships.

```yaml
apiVersion: archiyaml/v1
kind: ApplicationComponent
metadata:
  name: application-component
  title: Tracking backend
  description: A replaceable software module that packages application functionality
    along implementation boundaries.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/ApplicationComponent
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
    runtime: python
    repository: https://example.org/orders/backend
```

## Adapt the template

Choose a unique `metadata.name` and a descriptive `metadata.title`. Replace the sample owner, labels, links and `spec.properties` with project data or remove the optional fields.

```sh
archiyaml describe ApplicationComponent
archiyaml template ApplicationComponent --output application-component.yaml
```

Run the commands in a scratch directory with the [CLI installed](../../installation.md#install-the-cli). The template command creates a new file and refuses to overwrite an existing one.

[Vocabulary source](../../sources.md#kind-definitions-and-provenance) · The Open Group, N221, p. 8.
