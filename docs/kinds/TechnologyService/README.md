# Technology Service

[All kinds](../README.md) · [YAML template](../../../src/contract/templates/technology/TechnologyService.yaml) · [Resource fields](../../resources.md)

**TechnologyService** · ArchiMate 3.2 element · `technology`

Defined infrastructure behavior offered to consumers through the technology environment.

## When to use it

What infrastructure functionality can another participant consume?

**Related kind** · [TechnologyInterface](../TechnologyInterface/README.md) — An access point through which a consumer reaches an infrastructure service.

## Example

Applications use versioned object storage. The storage team can change the underlying cluster while preserving that service.

Save this resource as `technology-service.yaml` in the directory named by `spec.elements`. Add `technology-service.yaml` to a view’s `nodes` and use `technology-service` as the ID in relationships.

```yaml
apiVersion: archiyaml/v1
kind: TechnologyService
metadata:
  name: technology-service
  title: Object storage
  description: Defined infrastructure behavior offered to consumers through the technology
    environment.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/TechnologyService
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
    storageClass: standard
    versioning: true
```

## Adapt the template

Choose a unique `metadata.name` and a descriptive `metadata.title`. Replace the sample owner, labels, links and `spec.properties` with project data or remove the optional fields.

```sh
archiyaml describe TechnologyService
archiyaml template TechnologyService --output technology-service.yaml
```

Run the commands in a scratch directory with the [CLI installed](../../installation.md#install-the-cli). The template command creates a new file and refuses to overwrite an existing one.

[Vocabulary source](../../sources.md#kind-definitions-and-provenance) · The Open Group, N221, p. 10.
