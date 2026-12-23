# Location

[All kinds](../README.md) · [YAML template](../../../src/contract/templates/composite/Location.yaml) · [Resource fields](../../resources.md)

**Location** · ArchiMate 3.2 element · `composite`

A conceptual or physical position where structures are situated or behavior occurs.

## When to use it

Where is the concept situated or the activity performed?

**Related kind** · [Facility](../Facility/README.md) — A physical structure or environment in which resources or activities can be situated.

## Example

Amsterdam identifies where depot activity takes place. The city supplies geographic context for several facilities.

Save this resource as `location.yaml` in the directory named by `spec.elements`. Add `location.yaml` to a view’s `nodes` and use `location` as the ID in relationships.

```yaml
apiVersion: archiyaml/v1
kind: Location
metadata:
  name: location
  title: Amsterdam
  description: A conceptual or physical position where structures are situated or
    behavior occurs.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/Location
  tags:
  - orders
  - composite
  links:
  - title: Architecture handbook
    url: https://example.org/docs/fulfillment
spec:
  group: composite
  owner: enterprise-architecture
  system: order-fulfillment
  lifecycle: production
  properties:
    country: NL
    timezone: Europe/Amsterdam
```

## Adapt the template

Choose a unique `metadata.name` and a descriptive `metadata.title`. Replace the sample owner, labels, links and `spec.properties` with project data or remove the optional fields.

```sh
archiyaml describe Location
archiyaml template Location --output location.yaml
```

Run the commands in a scratch directory with the [CLI installed](../../installation.md#install-the-cli). The template command creates a new file and refuses to overwrite an existing one.

[Vocabulary source](../../sources.md#kind-definitions-and-provenance) · The Open Group, N221, p. 13.
