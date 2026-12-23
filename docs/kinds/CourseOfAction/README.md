# Course Of Action

[All kinds](../README.md) · [YAML template](../../../src/contract/templates/strategy/CourseOfAction.yaml) · [Resource fields](../../resources.md)

**CourseOfAction** · ArchiMate 3.2 element · `strategy`

A strategic approach that arranges resources and capabilities to pursue a goal.

## When to use it

How will the organization use its abilities and assets to reach the goal?

**Related kind** · [WorkPackage](../WorkPackage/README.md) — A defined set of implementation activities with a specified result, timeframe and resource limits.

## Example

The carrier plans to consolidate shipments over six months to reduce costs by 8%. This records the chosen approach to saving money.

Save this resource as `course-of-action.yaml` in the directory named by `spec.elements`. Add `course-of-action.yaml` to a view’s `nodes` and use `course-of-action` as the ID in relationships.

```yaml
apiVersion: archiyaml/v1
kind: CourseOfAction
metadata:
  name: course-of-action
  title: Consolidate shipments
  description: A strategic approach that arranges resources and capabilities to pursue
    a goal.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/CourseOfAction
  tags:
  - orders
  - strategy
  links:
  - title: Architecture handbook
    url: https://example.org/docs/fulfillment
spec:
  group: strategy
  owner: strategy-team
  system: order-fulfillment
  lifecycle: production
  properties:
    horizonMonths: 6
    expectedSavingsPercent: 8
```

## Adapt the template

Choose a unique `metadata.name` and a descriptive `metadata.title`. Replace the sample owner, labels, links and `spec.properties` with project data or remove the optional fields.

```sh
archiyaml describe CourseOfAction
archiyaml template CourseOfAction --output course-of-action.yaml
```

Run the commands in a scratch directory with the [CLI installed](../../installation.md#install-the-cli). The template command creates a new file and refuses to overwrite an existing one.

[Vocabulary source](../../sources.md#kind-definitions-and-provenance) · The Open Group, N221, p. 5.
