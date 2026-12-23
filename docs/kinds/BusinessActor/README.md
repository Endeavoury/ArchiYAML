# Business Actor

[All kinds](../README.md) · [YAML template](../../../src/contract/templates/business/BusinessActor.yaml) · [Resource fields](../../resources.md)

**BusinessActor** · ArchiMate 3.2 element · `business`

A person, organizational unit or other business entity able to carry out business behavior.

## When to use it

Who performs the work?

**Related kind** · [BusinessRole](../BusinessRole/README.md) — A set of responsibilities or a part in an activity that a business actor can take on.

## Example

The north depot performs dispatch work for its region. It can take on several responsibilities as staffing changes.

Save this resource as `business-actor.yaml` in the directory named by `spec.elements`. Add `business-actor.yaml` to a view’s `nodes` and use `business-actor` as the ID in relationships.

```yaml
apiVersion: archiyaml/v1
kind: BusinessActor
metadata:
  name: business-actor
  title: North depot
  description: A person, organizational unit or other business entity able to carry
    out business behavior.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/BusinessActor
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
    department: logistics
    region: north
```

## Adapt the template

Choose a unique `metadata.name` and a descriptive `metadata.title`. Replace the sample owner, labels, links and `spec.properties` with project data or remove the optional fields.

```sh
archiyaml describe BusinessActor
archiyaml template BusinessActor --output business-actor.yaml
```

Run the commands in a scratch directory with the [CLI installed](../../installation.md#install-the-cli). The template command creates a new file and refuses to overwrite an existing one.

[Vocabulary source](../../sources.md#kind-definitions-and-provenance) · The Open Group, N221, p. 6.
