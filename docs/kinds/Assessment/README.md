# Assessment

[All kinds](../README.md) · [YAML template](../../../src/contract/templates/motivation/Assessment.yaml) · [Resource fields](../../resources.md)

**Assessment** · ArchiMate 3.2 element · `motivation`

A conclusion reached by evaluating the enterprise in light of a driver.

## When to use it

What did analysis of the current situation reveal?

**Related kind** · [Driver](../Driver/README.md) — A condition inside or outside the organization that creates pressure to set goals or make changes.

## Example

A study of dispatch times finds that manual scheduling delays departures. Keep the finding and its supporting evidence together.

Save this resource as `assessment.yaml` in the directory named by `spec.elements`. Add `assessment.yaml` to a view’s `nodes` and use `assessment` as the ID in relationships.

```yaml
apiVersion: archiyaml/v1
kind: Assessment
metadata:
  name: assessment
  title: Manual dispatch causes delays
  description: A conclusion reached by evaluating the enterprise in light of a driver.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/Assessment
  tags:
  - orders
  - motivation
  links:
  - title: Architecture handbook
    url: https://example.org/docs/fulfillment
spec:
  group: motivation
  owner: portfolio-office
  system: order-fulfillment
  lifecycle: production
  properties:
    evidence: dispatch-time-study
    impact: high
```

## Adapt the template

Choose a unique `metadata.name` and a descriptive `metadata.title`. Replace the sample owner, labels, links and `spec.properties` with project data or remove the optional fields.

```sh
archiyaml describe Assessment
archiyaml template Assessment --output assessment.yaml
```

Run the commands in a scratch directory with the [CLI installed](../../installation.md#install-the-cli). The template command creates a new file and refuses to overwrite an existing one.

[Vocabulary source](../../sources.md#kind-definitions-and-provenance) · The Open Group, N221, p. 3.
