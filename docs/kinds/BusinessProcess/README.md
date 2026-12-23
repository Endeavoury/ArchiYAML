# Business Process

[All kinds](../README.md) · [YAML template](../../../src/contract/templates/business/BusinessProcess.yaml) · [Resource fields](../../resources.md)

**BusinessProcess** · ArchiMate 3.2 element · `business`

An ordered set of business activities organized around producing a particular business result.

## When to use it

What happens in sequence to produce the result?

**Related kind** · [BusinessFunction](../BusinessFunction/README.md) — Business activities grouped by a shared criterion such as skills, resources or organizational responsibility.

## Example

Order receipt starts fulfillment. The process ends when the carrier accepts the parcel, with a target duration of eight hours.

Save this resource as `business-process.yaml` in the directory named by `spec.elements`. Add `business-process.yaml` to a view’s `nodes` and use `business-process` as the ID in relationships.

```yaml
apiVersion: archiyaml/v1
kind: BusinessProcess
metadata:
  name: business-process
  title: Fulfill order
  description: An ordered set of business activities organized around producing a
    particular business result.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/BusinessProcess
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
    trigger: Order received
    completion: Parcel handed to carrier
    targetHours: 8
```

## Adapt the template

Choose a unique `metadata.name` and a descriptive `metadata.title`. Replace the sample owner, labels, links and `spec.properties` with project data or remove the optional fields.

```sh
archiyaml describe BusinessProcess
archiyaml template BusinessProcess --output business-process.yaml
```

Run the commands in a scratch directory with the [CLI installed](../../installation.md#install-the-cli). The template command creates a new file and refuses to overwrite an existing one.

[Vocabulary source](../../sources.md#kind-definitions-and-provenance) · The Open Group, N221, p. 6.
