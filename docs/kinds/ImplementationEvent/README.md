# Implementation Event

[All kinds](../README.md) · [YAML template](../../../src/contract/templates/implementation_migration/ImplementationEvent.yaml) · [Resource fields](../../resources.md)

**ImplementationEvent** · ArchiMate 3.2 element · `implementation_migration`

A change of state that matters to an implementation or migration effort.

## When to use it

What milestone or transition has occurred in the change program?

**Related kind** · [Plateau](../Plateau/README.md) — An architecture configuration that remains relatively stable for a period of time.

## Example

Pilot completion marks the point when rollout planning can begin. The team schedules the milestone for 31 May 2026.

Save this resource as `implementation-event.yaml` in the directory named by `spec.elements`. Add `implementation-event.yaml` to a view’s `nodes` and use `implementation-event` as the ID in relationships.

```yaml
apiVersion: archiyaml/v1
kind: ImplementationEvent
metadata:
  name: implementation-event
  title: Pilot completed
  description: A change of state that matters to an implementation or migration effort.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/ImplementationEvent
  tags:
  - orders
  - implementation-migration
  links:
  - title: Architecture handbook
    url: https://example.org/docs/fulfillment
spec:
  group: implementation_migration
  owner: delivery-program
  system: order-fulfillment
  lifecycle: production
  properties:
    milestone: pilot-exit
    plannedDate: '2026-05-31'
```

## Adapt the template

Choose a unique `metadata.name` and a descriptive `metadata.title`. Replace the sample owner, labels, links and `spec.properties` with project data or remove the optional fields.

```sh
archiyaml describe ImplementationEvent
archiyaml template ImplementationEvent --output implementation-event.yaml
```

Run the commands in a scratch directory with the [CLI installed](../../installation.md#install-the-cli). The template command creates a new file and refuses to overwrite an existing one.

[Vocabulary source](../../sources.md#kind-definitions-and-provenance) · The Open Group, N221, p. 12.
