# Business Function

[All kinds](../README.md) · [YAML template](../../../src/contract/templates/business/BusinessFunction.yaml) · [Resource fields](../../resources.md)

**BusinessFunction** · ArchiMate 3.2 element · `business`

Business activities grouped by a shared criterion such as skills, resources or organizational responsibility.

## When to use it

Which work belongs together because it uses the same expertise?

**Related kind** · [BusinessProcess](../BusinessProcess/README.md) — An ordered set of business activities organized around producing a particular business result.

## Example

Regional dispatch groups the work of planning routes and capacity for the next seven days. The same planning work supports many orders.

Save this resource as `business-function.yaml` in the directory named by `spec.elements`. Add `business-function.yaml` to a view’s `nodes` and use `business-function` as the ID in relationships.

```yaml
apiVersion: archiyaml/v1
kind: BusinessFunction
metadata:
  name: business-function
  title: Logistics planning
  description: Business activities grouped by a shared criterion such as skills, resources
    or organizational responsibility.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/BusinessFunction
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
    scope: regional-dispatch
    planningHorizonDays: 7
```

## Adapt the template

Choose a unique `metadata.name` and a descriptive `metadata.title`. Replace the sample owner, labels, links and `spec.properties` with project data or remove the optional fields.

```sh
archiyaml describe BusinessFunction
archiyaml template BusinessFunction --output business-function.yaml
```

Run the commands in a scratch directory with the [CLI installed](../../installation.md#install-the-cli). The template command creates a new file and refuses to overwrite an existing one.

[Vocabulary source](../../sources.md#kind-definitions-and-provenance) · The Open Group, N221, p. 6.
