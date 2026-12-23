# Technology Event

[All kinds](../README.md) · [YAML template](../../../src/contract/templates/technology/TechnologyEvent.yaml) · [Resource fields](../../resources.md)

**TechnologyEvent** · ArchiMate 3.2 element · `technology`

A transition in the state of infrastructure or its operating environment.

## When to use it

What changed in the infrastructure?

**Related kind** · [ApplicationEvent](../ApplicationEvent/README.md) — A transition in application state that can be observed or acted upon.

## Example

Disk usage reaches the configured 98% threshold. This state change can trigger a cleanup or an operator notification.

Save this resource as `technology-event.yaml` in the directory named by `spec.elements`. Add `technology-event.yaml` to a view’s `nodes` and use `technology-event` as the ID in relationships.

```yaml
apiVersion: archiyaml/v1
kind: TechnologyEvent
metadata:
  name: technology-event
  title: Disk full
  description: A transition in the state of infrastructure or its operating environment.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/TechnologyEvent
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
    metric: disk-used-percent
    threshold: 98
```

## Adapt the template

Choose a unique `metadata.name` and a descriptive `metadata.title`. Replace the sample owner, labels, links and `spec.properties` with project data or remove the optional fields.

```sh
archiyaml describe TechnologyEvent
archiyaml template TechnologyEvent --output technology-event.yaml
```

Run the commands in a scratch directory with the [CLI installed](../../installation.md#install-the-cli). The template command creates a new file and refuses to overwrite an existing one.

[Vocabulary source](../../sources.md#kind-definitions-and-provenance) · The Open Group, N221, p. 10.
