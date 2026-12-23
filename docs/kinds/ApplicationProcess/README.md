# Application Process

[All kinds](../README.md) · [YAML template](../../../src/contract/templates/application/ApplicationProcess.yaml) · [Resource fields](../../resources.md)

**ApplicationProcess** · ArchiMate 3.2 element · `application`

A sequence of application activities that produces a particular result.

## When to use it

Which automated steps produce the result and in what order?

**Related kind** · [ApplicationFunction](../ApplicationFunction/README.md) — Automated behavior performed by an application component to carry out a responsibility.

## Example

Every 15 minutes, the application synchronizes shipments. The process coordinates the steps and allows up to three retries.

Save this resource as `application-process.yaml` in the directory named by `spec.elements`. Add `application-process.yaml` to a view’s `nodes` and use `application-process` as the ID in relationships.

```yaml
apiVersion: archiyaml/v1
kind: ApplicationProcess
metadata:
  name: application-process
  title: Synchronize shipments
  description: A sequence of application activities that produces a particular result.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/ApplicationProcess
  tags:
  - orders
  - application
  links:
  - title: Architecture handbook
    url: https://example.org/docs/fulfillment
spec:
  group: application
  owner: order-platform
  system: order-fulfillment
  lifecycle: production
  properties:
    schedule: '*/15 * * * *'
    retryLimit: 3
```

## Adapt the template

Choose a unique `metadata.name` and a descriptive `metadata.title`. Replace the sample owner, labels, links and `spec.properties` with project data or remove the optional fields.

```sh
archiyaml describe ApplicationProcess
archiyaml template ApplicationProcess --output application-process.yaml
```

Run the commands in a scratch directory with the [CLI installed](../../installation.md#install-the-cli). The template command creates a new file and refuses to overwrite an existing one.

[Vocabulary source](../../sources.md#kind-definitions-and-provenance) · The Open Group, N221, p. 8.
