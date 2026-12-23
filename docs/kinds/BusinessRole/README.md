# Business Role

[All kinds](../README.md) · [YAML template](../../../src/contract/templates/business/BusinessRole.yaml) · [Resource fields](../../resources.md)

**BusinessRole** · ArchiMate 3.2 element · `business`

A set of responsibilities or a part in an activity that a business actor can take on.

## When to use it

In what capacity does the actor participate?

**Related kind** · [BusinessActor](../BusinessActor/README.md) — A person, organizational unit or other business entity able to carry out business behavior.

## Example

A dispatcher allocates carriers and confirms departures. Different employees can take this role on successive shifts.

Save this resource as `business-role.yaml` in the directory named by `spec.elements`. Add `business-role.yaml` to a view’s `nodes` and use `business-role` as the ID in relationships.

```yaml
apiVersion: archiyaml/v1
kind: BusinessRole
metadata:
  name: business-role
  title: Dispatcher
  description: A set of responsibilities or a part in an activity that a business
    actor can take on.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/BusinessRole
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
    responsibilities:
    - allocate carrier
    - confirm departure
```

## Adapt the template

Choose a unique `metadata.name` and a descriptive `metadata.title`. Replace the sample owner, labels, links and `spec.properties` with project data or remove the optional fields.

```sh
archiyaml describe BusinessRole
archiyaml template BusinessRole --output business-role.yaml
```

Run the commands in a scratch directory with the [CLI installed](../../installation.md#install-the-cli). The template command creates a new file and refuses to overwrite an existing one.

[Vocabulary source](../../sources.md#kind-definitions-and-provenance) · The Open Group, N221, p. 6.
