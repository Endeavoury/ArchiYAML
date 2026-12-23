# Communication Network

[All kinds](../README.md) · [YAML template](../../../src/contract/templates/technology/CommunicationNetwork.yaml) · [Resource fields](../../resources.md)

**CommunicationNetwork** · ArchiMate 3.2 element · `technology`

The infrastructure and behavior connecting devices or system software to carry and route data.

## When to use it

What network transports the data?

**Related kind** · [Path](../Path/README.md) — A connection through which technology participants can exchange data, energy or physical material.

## Example

An Ethernet LAN connects depot devices in a star topology. Model the network when its infrastructure matters to the design.

Save this resource as `communication-network.yaml` in the directory named by `spec.elements`. Add `communication-network.yaml` to a view’s `nodes` and use `communication-network` as the ID in relationships.

```yaml
apiVersion: archiyaml/v1
kind: CommunicationNetwork
metadata:
  name: communication-network
  title: Depot LAN
  description: The infrastructure and behavior connecting devices or system software
    to carry and route data.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/CommunicationNetwork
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
    topology: star
    medium: ethernet
```

## Adapt the template

Choose a unique `metadata.name` and a descriptive `metadata.title`. Replace the sample owner, labels, links and `spec.properties` with project data or remove the optional fields.

```sh
archiyaml describe CommunicationNetwork
archiyaml template CommunicationNetwork --output communication-network.yaml
```

Run the commands in a scratch directory with the [CLI installed](../../installation.md#install-the-cli). The template command creates a new file and refuses to overwrite an existing one.

[Vocabulary source](../../sources.md#kind-definitions-and-provenance) · The Open Group, N221, p. 9.
