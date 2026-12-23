# Technology Process

[All kinds](../README.md) · [YAML template](../../../src/contract/templates/technology/TechnologyProcess.yaml) · [Resource fields](../../resources.md)

**TechnologyProcess** · ArchiMate 3.2 element · `technology`

An ordered set of infrastructure activities that produces a defined operational result.

## When to use it

Which infrastructure steps lead to the operational result?

**Related kind** · [TechnologyFunction](../TechnologyFunction/README.md) — A related set of infrastructure operations performed by a technology resource.

## Example

The operations team rehearses backup restoration quarterly. The recovery steps have a combined target of 45 minutes.

Save this resource as `technology-process.yaml` in the directory named by `spec.elements`. Add `technology-process.yaml` to a view’s `nodes` and use `technology-process` as the ID in relationships.

```yaml
apiVersion: archiyaml/v1
kind: TechnologyProcess
metadata:
  name: technology-process
  title: Restore backup
  description: An ordered set of infrastructure activities that produces a defined
    operational result.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/TechnologyProcess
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
    recoveryMinutes: 45
    drillFrequency: quarterly
```

## Adapt the template

Choose a unique `metadata.name` and a descriptive `metadata.title`. Replace the sample owner, labels, links and `spec.properties` with project data or remove the optional fields.

```sh
archiyaml describe TechnologyProcess
archiyaml template TechnologyProcess --output technology-process.yaml
```

Run the commands in a scratch directory with the [CLI installed](../../installation.md#install-the-cli). The template command creates a new file and refuses to overwrite an existing one.

[Vocabulary source](../../sources.md#kind-definitions-and-provenance) · The Open Group, N221, p. 10.
