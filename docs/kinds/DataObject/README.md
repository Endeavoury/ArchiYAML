# Data Object

[All kinds](../README.md) · [YAML template](../../../src/contract/templates/application/DataObject.yaml) · [Resource fields](../../resources.md)

**DataObject** · ArchiMate 3.2 element · `application`

Information arranged in a form that software can process automatically.

## When to use it

Which logical data structure does the software process?

**Related kind** · [Artifact](../Artifact/README.md) — A concrete data item used or produced when software is built, deployed or operated.

## Example

The tracking application processes a JSON record for each shipment. The record carries an internal classification and a 90-day retention period.

Save this resource as `data-object.yaml` in the directory named by `spec.elements`. Add `data-object.yaml` to a view’s `nodes` and use `data-object` as the ID in relationships.

```yaml
apiVersion: archiyaml/v1
kind: DataObject
metadata:
  name: data-object
  title: Tracking record
  description: Information arranged in a form that software can process automatically.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/DataObject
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
    format: JSON
    retentionDays: 90
    classification: internal
```

## Adapt the template

Choose a unique `metadata.name` and a descriptive `metadata.title`. Replace the sample owner, labels, links and `spec.properties` with project data or remove the optional fields.

```sh
archiyaml describe DataObject
archiyaml template DataObject --output data-object.yaml
```

Run the commands in a scratch directory with the [CLI installed](../../installation.md#install-the-cli). The template command creates a new file and refuses to overwrite an existing one.

[Vocabulary source](../../sources.md#kind-definitions-and-provenance) · The Open Group, N221, p. 8.
