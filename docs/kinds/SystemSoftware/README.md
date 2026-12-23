# System Software

[All kinds](../README.md) · [YAML template](../../../src/contract/templates/technology/SystemSoftware.yaml) · [Resource fields](../../resources.md)

**SystemSoftware** · ArchiMate 3.2 element · `technology`

Software that supplies an environment for executing other software or storing and using data.

## When to use it

What software provides the operating or execution environment?

**Related kind** · [ApplicationComponent](../ApplicationComponent/README.md) — A replaceable software module that packages application functionality along implementation boundaries.

## Example

The server runs Linux from Debian’s stable channel. This software provides the environment in which tracking processes execute.

Save this resource as `system-software.yaml` in the directory named by `spec.elements`. Add `system-software.yaml` to a view’s `nodes` and use `system-software` as the ID in relationships.

```yaml
apiVersion: archiyaml/v1
kind: SystemSoftware
metadata:
  name: system-software
  title: Linux
  description: Software that supplies an environment for executing other software
    or storing and using data.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/SystemSoftware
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
    distribution: Debian
    updateChannel: stable
```

## Adapt the template

Choose a unique `metadata.name` and a descriptive `metadata.title`. Replace the sample owner, labels, links and `spec.properties` with project data or remove the optional fields.

```sh
archiyaml describe SystemSoftware
archiyaml template SystemSoftware --output system-software.yaml
```

Run the commands in a scratch directory with the [CLI installed](../../installation.md#install-the-cli). The template command creates a new file and refuses to overwrite an existing one.

[Vocabulary source](../../sources.md#kind-definitions-and-provenance) · The Open Group, N221, p. 9.
