# Distribution Network

[All kinds](../README.md) · [YAML template](../../../src/contract/templates/physical/DistributionNetwork.yaml) · [Resource fields](../../resources.md)

**DistributionNetwork** · ArchiMate 3.2 element · `physical`

Physical infrastructure used to transport material or energy between places.

## When to use it

What carries goods or energy between sites?

**Related kind** · [CommunicationNetwork](../CommunicationNetwork/README.md) — The infrastructure and behavior connecting devices or system software to carry and route data.

## Example

A rail network carries freight between the Amsterdam and Rotterdam terminals. Use it to show how physical goods move between sites.

Save this resource as `distribution-network.yaml` in the directory named by `spec.elements`. Add `distribution-network.yaml` to a view’s `nodes` and use `distribution-network` as the ID in relationships.

```yaml
apiVersion: archiyaml/v1
kind: DistributionNetwork
metadata:
  name: distribution-network
  title: Rail network
  description: Physical infrastructure used to transport material or energy between
    places.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/DistributionNetwork
  tags:
  - orders
  - physical
  links:
  - title: Architecture handbook
    url: https://example.org/docs/fulfillment
spec:
  group: physical
  owner: depot-operations
  system: order-fulfillment
  lifecycle: production
  properties:
    mode: rail
    terminals:
    - Amsterdam
    - Rotterdam
```

## Adapt the template

Choose a unique `metadata.name` and a descriptive `metadata.title`. Replace the sample owner, labels, links and `spec.properties` with project data or remove the optional fields.

```sh
archiyaml describe DistributionNetwork
archiyaml template DistributionNetwork --output distribution-network.yaml
```

Run the commands in a scratch directory with the [CLI installed](../../installation.md#install-the-cli). The template command creates a new file and refuses to overwrite an existing one.

[Vocabulary source](../../sources.md#kind-definitions-and-provenance) · The Open Group, N221, p. 11.
