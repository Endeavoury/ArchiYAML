# Device

[All kinds](../README.md) · [YAML template](../../../src/contract/templates/technology/Device.yaml) · [Resource fields](../../resources.md)

**Device** · ArchiMate 3.2 element · `technology`

Physical computing equipment capable of storing or running deployed software and artifacts.

## When to use it

Which tangible IT hardware is involved?

**Related kind** · [Equipment](../Equipment/README.md) — A machine, tool or instrument used to handle, transform, move or store physical materials.

## Example

Warehouse staff use a handheld scanner connected over Wi-Fi. Its asset tag identifies the physical unit.

Save this resource as `device.yaml` in the directory named by `spec.elements`. Add `device.yaml` to a view’s `nodes` and use `device` as the ID in relationships.

```yaml
apiVersion: archiyaml/v1
kind: Device
metadata:
  name: device
  title: Handheld scanner
  description: Physical computing equipment capable of storing or running deployed
    software and artifacts.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/Device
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
    assetTag: SCN-102
    connectivity: Wi-Fi
```

## Adapt the template

Choose a unique `metadata.name` and a descriptive `metadata.title`. Replace the sample owner, labels, links and `spec.properties` with project data or remove the optional fields.

```sh
archiyaml describe Device
archiyaml template Device --output device.yaml
```

Run the commands in a scratch directory with the [CLI installed](../../installation.md#install-the-cli). The template command creates a new file and refuses to overwrite an existing one.

[Vocabulary source](../../sources.md#kind-definitions-and-provenance) · The Open Group, N221, p. 9.
