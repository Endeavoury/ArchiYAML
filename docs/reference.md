# ArchiMate 3.2 type reference

Generated from [catalog.yaml](../catalog.yaml). See [verification notes](sources.md).

Save each element or junction as its own file named `<id>.yaml` in the element directory. Copy relationship list items into `relationships`. Set `metadata.name` to a stable ID and edit `metadata.title` for display. See the [resource guide](resources.md) for field meanings and optional example data.

Relationships point from `spec.source` to `spec.target` by ID. Undirected Association has no semantic order. The examples share these endpoint elements.

- [Fulfill order](../examples/relationship-elements/fulfill.yaml)

- [Pack order](../examples/relationship-elements/pack.yaml)

- [Ship order](../examples/relationship-elements/ship.yaml)

- [Regional operations](../examples/relationship-elements/team.yaml)

- [North depot](../examples/relationship-elements/depot.yaml)

- [Dispatcher](../examples/relationship-elements/dispatcher.yaml)

- [Senior dispatcher](../examples/relationship-elements/senior.yaml)

- [Compute arrival time](../examples/relationship-elements/compute.yaml)

- [Order tracking](../examples/relationship-elements/tracking.yaml)

- [Sales order](../examples/relationship-elements/order.yaml)

- [Rising delivery costs](../examples/relationship-elements/cost.yaml)

- [Faster delivery](../examples/relationship-elements/speed.yaml)

- [Order received](../examples/relationship-elements/received.yaml)

## motivation in `elements`

### [Stakeholder](../templates/motivation/Stakeholder.yaml)

Party with an interest in the architecture.

```yaml
apiVersion: archyaml/v1
kind: Stakeholder
metadata:
  name: stakeholder
  title: Operations director
  description: Party with an interest in the architecture.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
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
    concerns:
    - delivery time
    - unit cost
    reviewCadence: monthly
```

### [Driver](../templates/motivation/Driver.yaml)

Condition that motivates change.

```yaml
apiVersion: archyaml/v1
kind: Driver
metadata:
  name: driver
  title: Rising delivery costs
  description: Condition that motivates change.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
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
    metric: cost-per-shipment
    annualIncreasePercent: 12
```

### [Assessment](../templates/motivation/Assessment.yaml)

Finding about a driver.

```yaml
apiVersion: archyaml/v1
kind: Assessment
metadata:
  name: assessment
  title: Manual dispatch causes delays
  description: Finding about a driver.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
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

### [Goal](../templates/motivation/Goal.yaml)

Desired future state.

```yaml
apiVersion: archyaml/v1
kind: Goal
metadata:
  name: goal
  title: Faster delivery
  description: Desired future state.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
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
    measure: delivery-hours
    target: 48
```

### [Outcome](../templates/motivation/Outcome.yaml)

Concrete result.

```yaml
apiVersion: archyaml/v1
kind: Outcome
metadata:
  name: outcome
  title: Orders delivered within two days
  description: Concrete result.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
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
    observedPercent: 96
    period: 2026-Q3
```

### [Principle](../templates/motivation/Principle.yaml)

General rule for decisions.

```yaml
apiVersion: archyaml/v1
kind: Principle
metadata:
  name: principle
  title: Capture information once
  description: General rule for decisions.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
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
    rationale: Reduce rekeying
    exceptionAuthority: data-governance
```

### [Requirement](../templates/motivation/Requirement.yaml)

Specific need to satisfy.

```yaml
apiVersion: archyaml/v1
kind: Requirement
metadata:
  name: requirement
  title: Send dispatch notifications
  description: Specific need to satisfy.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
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
    priority: must
    acceptance: Notify the customer within five minutes
```

### [Constraint](../templates/motivation/Constraint.yaml)

Restriction on a solution.

```yaml
apiVersion: archyaml/v1
kind: Constraint
metadata:
  name: constraint
  title: No customer data outside the EU
  description: Restriction on a solution.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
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
    scope: customer-records
    permittedRegions:
    - EU
```

### [Meaning](../templates/motivation/Meaning.yaml)

Interpretation in context.

```yaml
apiVersion: archyaml/v1
kind: Meaning
metadata:
  name: meaning
  title: Shipped means carrier accepted
  description: Interpretation in context.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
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
    context: order-status
    code: SHIPPED
```

### [Value](../templates/motivation/Value.yaml)

Perceived benefit or worth.

```yaml
apiVersion: archyaml/v1
kind: Value
metadata:
  name: value
  title: Peace of mind
  description: Perceived benefit or worth.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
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
    beneficiary: customer
    indicator: satisfaction-score
```

## strategy in `elements`

### [Resource](../templates/strategy/Resource.yaml)

Asset under organizational control.

```yaml
apiVersion: archyaml/v1
kind: Resource
metadata:
  name: resource
  title: Carrier fleet
  description: Asset under organizational control.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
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
    vehicles: 24
    availability: weekdays
```

### [Capability](../templates/strategy/Capability.yaml)

Ability to perform.

```yaml
apiVersion: archyaml/v1
kind: Capability
metadata:
  name: capability
  title: Order management
  description: Ability to perform.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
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
    currentMaturity: 2
    targetMaturity: 4
```

### [ValueStream](../templates/strategy/ValueStream.yaml)

Stages creating value.

```yaml
apiVersion: archyaml/v1
kind: ValueStream
metadata:
  name: value-stream
  title: Order to cash
  description: Stages creating value.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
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
    stages:
    - capture
    - fulfill
    - invoice
    beneficiary: buyer
```

### [CourseOfAction](../templates/strategy/CourseOfAction.yaml)

Approach to a goal.

```yaml
apiVersion: archyaml/v1
kind: CourseOfAction
metadata:
  name: course-of-action
  title: Consolidate shipments
  description: Approach to a goal.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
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

## business in `elements`

### [BusinessActor](../templates/business/BusinessActor.yaml)

Entity that performs business behavior.

```yaml
apiVersion: archyaml/v1
kind: BusinessActor
metadata:
  name: business-actor
  title: North depot
  description: Entity that performs business behavior.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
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
    department: logistics
    region: north
```

### [BusinessRole](../templates/business/BusinessRole.yaml)

Responsibility for business behavior.

```yaml
apiVersion: archyaml/v1
kind: BusinessRole
metadata:
  name: business-role
  title: Dispatcher
  description: Responsibility for business behavior.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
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
    responsibilities:
    - allocate carrier
    - confirm departure
```

### [BusinessCollaboration](../templates/business/BusinessCollaboration.yaml)

Business participants working together.

```yaml
apiVersion: archyaml/v1
kind: BusinessCollaboration
metadata:
  name: business-collaboration
  title: Carrier alliance
  description: Business participants working together.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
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
    participants:
    - depot
    - carrier
    agreement: joint-dispatch
```

### [BusinessInterface](../templates/business/BusinessInterface.yaml)

Point of access to business services.

```yaml
apiVersion: archyaml/v1
kind: BusinessInterface
metadata:
  name: business-interface
  title: Service desk
  description: Point of access to business services.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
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
    channel: phone
    languages:
    - en
    - nl
```

### [BusinessProcess](../templates/business/BusinessProcess.yaml)

Sequence producing a business result.

```yaml
apiVersion: archyaml/v1
kind: BusinessProcess
metadata:
  name: business-process
  title: Fulfill order
  description: Sequence producing a business result.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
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

### [BusinessFunction](../templates/business/BusinessFunction.yaml)

Behavior grouped by business criteria.

```yaml
apiVersion: archyaml/v1
kind: BusinessFunction
metadata:
  name: business-function
  title: Logistics planning
  description: Behavior grouped by business criteria.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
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

### [BusinessInteraction](../templates/business/BusinessInteraction.yaml)

Collective business behavior.

```yaml
apiVersion: archyaml/v1
kind: BusinessInteraction
metadata:
  name: business-interaction
  title: Negotiate delivery slot
  description: Collective business behavior.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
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
    participants:
    - customer
    - dispatcher
    result: confirmed-slot
```

### [BusinessEvent](../templates/business/BusinessEvent.yaml)

Business state change.

```yaml
apiVersion: archyaml/v1
kind: BusinessEvent
metadata:
  name: business-event
  title: Order received
  description: Business state change.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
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
    publisher: sales
    eventCode: ORDER_RECEIVED
```

### [BusinessService](../templates/business/BusinessService.yaml)

Exposed business behavior.

```yaml
apiVersion: archyaml/v1
kind: BusinessService
metadata:
  name: business-service
  title: Home delivery
  description: Exposed business behavior.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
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
    customers:
    - households
    serviceWindow: weekdays
```

### [BusinessObject](../templates/business/BusinessObject.yaml)

Business domain concept.

```yaml
apiVersion: archyaml/v1
kind: BusinessObject
metadata:
  name: business-object
  title: Sales order
  description: Business domain concept.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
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
    identifier: orderNumber
    classification: confidential
```

### [Contract](../templates/business/Contract.yaml)

Agreement specifying rights and obligations.

```yaml
apiVersion: archyaml/v1
kind: Contract
metadata:
  name: contract
  title: Carrier agreement
  description: Agreement specifying rights and obligations.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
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
    renewalMonths: 12
    noticeDays: 30
```

### [Representation](../templates/business/Representation.yaml)

Perceptible form of information.

```yaml
apiVersion: archyaml/v1
kind: Representation
metadata:
  name: representation
  title: Printed receipt
  description: Perceptible form of information.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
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
    mediaType: application/pdf
    paperSize: A5
```

### [Product](../templates/business/Product.yaml)

Coherent offering with an agreement.

```yaml
apiVersion: archyaml/v1
kind: Product
metadata:
  name: product
  title: Express delivery subscription
  description: Coherent offering with an agreement.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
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
    market: retail
    billingCycle: monthly
```

## application in `elements`

### [ApplicationComponent](../templates/application/ApplicationComponent.yaml)

Modular application unit.

```yaml
apiVersion: archyaml/v1
kind: ApplicationComponent
metadata:
  name: application-component
  title: Tracking backend
  description: Modular application unit.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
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
    runtime: python
    repository: https://example.org/orders/backend
```

### [ApplicationCollaboration](../templates/application/ApplicationCollaboration.yaml)

Cooperating application components.

```yaml
apiVersion: archyaml/v1
kind: ApplicationCollaboration
metadata:
  name: application-collaboration
  title: Dispatch integration
  description: Cooperating application components.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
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
    integrationStyle: asynchronous
    participants:
    - orders
    - dispatch
```

### [ApplicationInterface](../templates/application/ApplicationInterface.yaml)

Access point for application services.

```yaml
apiVersion: archyaml/v1
kind: ApplicationInterface
metadata:
  name: application-interface
  title: Tracking API
  description: Access point for application services.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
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
    protocol: HTTPS
    specification: OpenAPI
    path: /v1/shipments
```

### [ApplicationFunction](../templates/application/ApplicationFunction.yaml)

Automated behavior of a component.

```yaml
apiVersion: archyaml/v1
kind: ApplicationFunction
metadata:
  name: application-function
  title: Compute arrival time
  description: Automated behavior of a component.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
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
    inputs:
    - route
    - departure
    output: estimated-arrival
```

### [ApplicationProcess](../templates/application/ApplicationProcess.yaml)

Sequence of application behaviors.

```yaml
apiVersion: archyaml/v1
kind: ApplicationProcess
metadata:
  name: application-process
  title: Synchronize shipments
  description: Sequence of application behaviors.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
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

### [ApplicationInteraction](../templates/application/ApplicationInteraction.yaml)

Collective application behavior.

```yaml
apiVersion: archyaml/v1
kind: ApplicationInteraction
metadata:
  name: application-interaction
  title: Exchange manifests
  description: Collective application behavior.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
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
    participants:
    - depot
    - carrier
    transport: AMQP
```

### [ApplicationEvent](../templates/application/ApplicationEvent.yaml)

Application state change.

```yaml
apiVersion: archyaml/v1
kind: ApplicationEvent
metadata:
  name: application-event
  title: Shipment saved
  description: Application state change.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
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
    topic: shipments.saved
    schemaVersion: 1
```

### [ApplicationService](../templates/application/ApplicationService.yaml)

Exposed application behavior.

```yaml
apiVersion: archyaml/v1
kind: ApplicationService
metadata:
  name: application-service
  title: Order tracking
  description: Exposed application behavior.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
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
    availabilityPercent: 99.9
    latencyP95Ms: 250
    supportWindow: 24x7
```

### [DataObject](../templates/application/DataObject.yaml)

Data structured for automated processing.

```yaml
apiVersion: archyaml/v1
kind: DataObject
metadata:
  name: data-object
  title: Tracking record
  description: Data structured for automated processing.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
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

## technology in `elements`

### [Node](../templates/technology/Node.yaml)

Computational or physical host.

```yaml
apiVersion: archyaml/v1
kind: Node
metadata:
  name: node
  title: Depot server
  description: Computational or physical host.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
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
    cpuCores: 8
    memoryGiB: 32
```

### [Device](../templates/technology/Device.yaml)

Physical IT resource.

```yaml
apiVersion: archyaml/v1
kind: Device
metadata:
  name: device
  title: Handheld scanner
  description: Physical IT resource.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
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

### [SystemSoftware](../templates/technology/SystemSoftware.yaml)

Software environment for execution or storage.

```yaml
apiVersion: archyaml/v1
kind: SystemSoftware
metadata:
  name: system-software
  title: Linux
  description: Software environment for execution or storage.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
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

### [TechnologyCollaboration](../templates/technology/TechnologyCollaboration.yaml)

Cooperating technology structures.

```yaml
apiVersion: archyaml/v1
kind: TechnologyCollaboration
metadata:
  name: technology-collaboration
  title: Storage cluster
  description: Cooperating technology structures.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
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
    replicas: 3
    quorum: 2
```

### [TechnologyInterface](../templates/technology/TechnologyInterface.yaml)

Access point for technology services.

```yaml
apiVersion: archyaml/v1
kind: TechnologyInterface
metadata:
  name: technology-interface
  title: Storage endpoint
  description: Access point for technology services.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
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
    protocol: HTTPS
    port: 443
```

### [Path](../templates/technology/Path.yaml)

Link for exchanging data or material.

```yaml
apiVersion: archyaml/v1
kind: Path
metadata:
  name: path
  title: Depot uplink
  description: Link for exchanging data or material.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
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
    bandwidthMbps: 1000
    redundant: true
```

### [CommunicationNetwork](../templates/technology/CommunicationNetwork.yaml)

Infrastructure for transmitting data.

```yaml
apiVersion: archyaml/v1
kind: CommunicationNetwork
metadata:
  name: communication-network
  title: Depot LAN
  description: Infrastructure for transmitting data.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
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

### [TechnologyFunction](../templates/technology/TechnologyFunction.yaml)

Grouped technology behavior.

```yaml
apiVersion: archyaml/v1
kind: TechnologyFunction
metadata:
  name: technology-function
  title: Packet filtering
  description: Grouped technology behavior.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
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
    policy: default-deny
    logDrops: true
```

### [TechnologyProcess](../templates/technology/TechnologyProcess.yaml)

Sequence of technology behaviors.

```yaml
apiVersion: archyaml/v1
kind: TechnologyProcess
metadata:
  name: technology-process
  title: Restore backup
  description: Sequence of technology behaviors.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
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

### [TechnologyInteraction](../templates/technology/TechnologyInteraction.yaml)

Collective technology behavior.

```yaml
apiVersion: archyaml/v1
kind: TechnologyInteraction
metadata:
  name: technology-interaction
  title: Replicate blocks
  description: Collective technology behavior.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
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
    replication: synchronous
    participants:
    - primary
    - standby
```

### [TechnologyEvent](../templates/technology/TechnologyEvent.yaml)

Technology state change.

```yaml
apiVersion: archyaml/v1
kind: TechnologyEvent
metadata:
  name: technology-event
  title: Disk full
  description: Technology state change.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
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
    metric: disk-used-percent
    threshold: 98
```

### [TechnologyService](../templates/technology/TechnologyService.yaml)

Exposed technology behavior.

```yaml
apiVersion: archyaml/v1
kind: TechnologyService
metadata:
  name: technology-service
  title: Object storage
  description: Exposed technology behavior.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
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
    storageClass: standard
    versioning: true
```

### [Artifact](../templates/technology/Artifact.yaml)

Concrete piece of data used or produced by IT.

```yaml
apiVersion: archyaml/v1
kind: Artifact
metadata:
  name: artifact
  title: Scanner firmware image
  description: Concrete piece of data used or produced by IT.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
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
    mediaType: application/octet-stream
    release: 2.1.0
```

## physical in `elements`

### [Equipment](../templates/physical/Equipment.yaml)

Machine for physical operations.

```yaml
apiVersion: archyaml/v1
kind: Equipment
metadata:
  name: equipment
  title: Sorting belt
  description: Machine for physical operations.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
  tags:
  - orders
  - physical
  links:
  - title: Architecture handbook
    url: https://example.org/docs/fulfillment
spec:
  group: physical
  owner: depot-operations
  system: order-fulfillment
  lifecycle: production
  properties:
    capacityPerHour: 1200
    maintenanceDays: 30
```

### [Facility](../templates/physical/Facility.yaml)

Physical environment for activities.

```yaml
apiVersion: archyaml/v1
kind: Facility
metadata:
  name: facility
  title: Distribution center
  description: Physical environment for activities.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
  tags:
  - orders
  - physical
  links:
  - title: Architecture handbook
    url: https://example.org/docs/fulfillment
spec:
  group: physical
  owner: depot-operations
  system: order-fulfillment
  lifecycle: production
  properties:
    floorAreaM2: 8500
    loadingBays: 12
```

### [DistributionNetwork](../templates/physical/DistributionNetwork.yaml)

Infrastructure transporting physical matter.

```yaml
apiVersion: archyaml/v1
kind: DistributionNetwork
metadata:
  name: distribution-network
  title: Rail network
  description: Infrastructure transporting physical matter.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
  tags:
  - orders
  - physical
  links:
  - title: Architecture handbook
    url: https://example.org/docs/fulfillment
spec:
  group: physical
  owner: depot-operations
  system: order-fulfillment
  lifecycle: production
  properties:
    mode: rail
    terminals:
    - Amsterdam
    - Rotterdam
```

### [Material](../templates/physical/Material.yaml)

Physical matter or energy.

```yaml
apiVersion: archyaml/v1
kind: Material
metadata:
  name: material
  title: Packing paper
  description: Physical matter or energy.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
  tags:
  - orders
  - physical
  links:
  - title: Architecture handbook
    url: https://example.org/docs/fulfillment
spec:
  group: physical
  owner: depot-operations
  system: order-fulfillment
  lifecycle: production
  properties:
    unit: kg
    recycledPercent: 80
```

## implementation_migration in `elements`

### [WorkPackage](../templates/implementation_migration/WorkPackage.yaml)

Bounded set of implementation tasks.

```yaml
apiVersion: archyaml/v1
kind: WorkPackage
metadata:
  name: work-package
  title: Deploy tracking
  description: Bounded set of implementation tasks.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
  tags:
  - orders
  - implementation-migration
  links:
  - title: Architecture handbook
    url: https://example.org/docs/fulfillment
spec:
  group: implementation_migration
  owner: delivery-program
  system: order-fulfillment
  lifecycle: production
  properties:
    start: '2026-03-01'
    finish: '2026-05-31'
    budgetEUR: 45000
```

### [Deliverable](../templates/implementation_migration/Deliverable.yaml)

Precisely defined work result.

```yaml
apiVersion: archyaml/v1
kind: Deliverable
metadata:
  name: deliverable
  title: Release package
  description: Precisely defined work result.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
  tags:
  - orders
  - implementation-migration
  links:
  - title: Architecture handbook
    url: https://example.org/docs/fulfillment
spec:
  group: implementation_migration
  owner: delivery-program
  system: order-fulfillment
  lifecycle: production
  properties:
    acceptance: Pilot sign-off
    revision: '1.0'
```

### [ImplementationEvent](../templates/implementation_migration/ImplementationEvent.yaml)

State change during implementation.

```yaml
apiVersion: archyaml/v1
kind: ImplementationEvent
metadata:
  name: implementation-event
  title: Pilot completed
  description: State change during implementation.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
  tags:
  - orders
  - implementation-migration
  links:
  - title: Architecture handbook
    url: https://example.org/docs/fulfillment
spec:
  group: implementation_migration
  owner: delivery-program
  system: order-fulfillment
  lifecycle: production
  properties:
    milestone: pilot-exit
    plannedDate: '2026-05-31'
```

### [Plateau](../templates/implementation_migration/Plateau.yaml)

Relatively stable architecture state.

```yaml
apiVersion: archyaml/v1
kind: Plateau
metadata:
  name: plateau
  title: Automated dispatch baseline
  description: Relatively stable architecture state.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
  tags:
  - orders
  - implementation-migration
  links:
  - title: Architecture handbook
    url: https://example.org/docs/fulfillment
spec:
  group: implementation_migration
  owner: delivery-program
  system: order-fulfillment
  lifecycle: production
  properties:
    effectiveFrom: '2026-06-01'
    scope: depot-operations
```

### [Gap](../templates/implementation_migration/Gap.yaml)

Difference between plateaus.

```yaml
apiVersion: archyaml/v1
kind: Gap
metadata:
  name: gap
  title: Missing tracking integration
  description: Difference between plateaus.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
  tags:
  - orders
  - implementation-migration
  links:
  - title: Architecture handbook
    url: https://example.org/docs/fulfillment
spec:
  group: implementation_migration
  owner: delivery-program
  system: order-fulfillment
  lifecycle: production
  properties:
    baseline: manual-dispatch
    target: automated-dispatch
    severity: high
```

## composite in `elements`

### [Grouping](../templates/composite/Grouping.yaml)

Concepts collected by a shared characteristic.

```yaml
apiVersion: archyaml/v1
kind: Grouping
metadata:
  name: grouping
  title: Dispatch domain
  description: Concepts collected by a shared characteristic.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
  tags:
  - orders
  - composite
  links:
  - title: Architecture handbook
    url: https://example.org/docs/fulfillment
spec:
  group: composite
  owner: enterprise-architecture
  system: order-fulfillment
  lifecycle: production
  properties:
    criterion: shared-responsibility
    scope: dispatch
```

### [Location](../templates/composite/Location.yaml)

Place or position.

```yaml
apiVersion: archyaml/v1
kind: Location
metadata:
  name: location
  title: Amsterdam
  description: Place or position.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
  tags:
  - orders
  - composite
  links:
  - title: Architecture handbook
    url: https://example.org/docs/fulfillment
spec:
  group: composite
  owner: enterprise-architecture
  system: order-fulfillment
  lifecycle: production
  properties:
    country: NL
    timezone: Europe/Amsterdam
```

## connector in `elements`

### [AndJunction](../templates/connector/AndJunction.yaml)

Join or split involving all branches.

```yaml
apiVersion: archyaml/v1
kind: AndJunction
metadata:
  name: and-junction
  title: Parallel checks
  description: Join or split involving all branches.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
  tags:
  - orders
  - connector
  links:
  - title: Architecture handbook
    url: https://example.org/docs/fulfillment
spec:
  group: connector
  owner: fulfillment-operations
  system: order-fulfillment
  lifecycle: production
  properties:
    condition: Complete inventory and payment checks
```

### [OrJunction](../templates/connector/OrJunction.yaml)

Join or split involving one or more branches.

```yaml
apiVersion: archyaml/v1
kind: OrJunction
metadata:
  name: or-junction
  title: Eligible carriers
  description: Join or split involving one or more branches.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
  tags:
  - orders
  - connector
  links:
  - title: Architecture handbook
    url: https://example.org/docs/fulfillment
spec:
  group: connector
  owner: fulfillment-operations
  system: order-fulfillment
  lifecycle: production
  properties:
    condition: Select one or more eligible carriers
```

## structural in `relationships`

### [Composition](../templates/structural/Composition.yaml)

Whole owns part. Fulfill order → Pack order.

```yaml
- apiVersion: archyaml/v1
  kind: Composition
  metadata:
    name: composition
    title: Fulfill order → Pack order
    description: Whole owns part.
    labels:
      domain: logistics
      portfolio: delivery
    annotations:
      example.org/review-cycle: quarterly
    tags:
    - orders
    - structural
    links:
    - title: Architecture handbook
      url: https://example.org/docs/fulfillment
  spec:
    source: fulfill
    target: pack
    owner: enterprise-architecture
    system: order-fulfillment
    lifecycle: production
    properties:
      partResponsibility: Pack the confirmed order
```

### [Aggregation](../templates/structural/Aggregation.yaml)

Collection groups independent member. Regional operations → North depot.

```yaml
- apiVersion: archyaml/v1
  kind: Aggregation
  metadata:
    name: aggregation
    title: Regional operations → North depot
    description: Collection groups independent member.
    labels:
      domain: logistics
      portfolio: delivery
    annotations:
      example.org/review-cycle: quarterly
    tags:
    - orders
    - structural
    links:
    - title: Architecture handbook
      url: https://example.org/docs/fulfillment
  spec:
    source: team
    target: depot
    owner: enterprise-architecture
    system: order-fulfillment
    lifecycle: production
    properties:
      membership: regional
```

### [Assignment](../templates/structural/Assignment.yaml)

Performer takes on responsibility. North depot → Dispatcher.

```yaml
- apiVersion: archyaml/v1
  kind: Assignment
  metadata:
    name: assignment
    title: North depot → Dispatcher
    description: Performer takes on responsibility.
    labels:
      domain: logistics
      portfolio: delivery
    annotations:
      example.org/review-cycle: quarterly
    tags:
    - orders
    - structural
    links:
    - title: Architecture handbook
      url: https://example.org/docs/fulfillment
  spec:
    source: depot
    target: dispatcher
    owner: enterprise-architecture
    system: order-fulfillment
    lifecycle: production
    properties:
      coverage: weekday-shift
```

### [Realization](../templates/structural/Realization.yaml)

Implementation makes abstraction possible. Compute arrival time → Order tracking.

```yaml
- apiVersion: archyaml/v1
  kind: Realization
  metadata:
    name: realization
    title: Compute arrival time → Order tracking
    description: Implementation makes abstraction possible.
    labels:
      domain: logistics
      portfolio: delivery
    annotations:
      example.org/review-cycle: quarterly
    tags:
    - orders
    - structural
    links:
    - title: Architecture handbook
      url: https://example.org/docs/fulfillment
  spec:
    source: compute
    target: tracking
    owner: enterprise-architecture
    system: order-fulfillment
    lifecycle: production
    properties:
      evidence: arrival-estimate-acceptance-test
```

## dependency in `relationships`

### [Serving](../templates/dependency/Serving.yaml)

Provider supports consumer. Order tracking → Fulfill order.

```yaml
- apiVersion: archyaml/v1
  kind: Serving
  metadata:
    name: serving
    title: Order tracking → Fulfill order
    description: Provider supports consumer.
    labels:
      domain: logistics
      portfolio: delivery
    annotations:
      example.org/review-cycle: quarterly
    tags:
    - orders
    - dependency
    links:
    - title: Architecture handbook
      url: https://example.org/docs/fulfillment
  spec:
    source: tracking
    target: fulfill
    owner: enterprise-architecture
    system: order-fulfillment
    lifecycle: production
    properties:
      criticality: high
      fallback: manual-tracking
```

### [Access](../templates/dependency/Access.yaml)

Accessor uses passive object. Fulfill order → Sales order. `accessMode` — How the source uses the target (`read`, `write`, `readWrite`, `unspecified`).

```yaml
- apiVersion: archyaml/v1
  kind: Access
  metadata:
    name: access
    title: Fulfill order → Sales order
    description: Accessor uses passive object.
    labels:
      domain: logistics
      portfolio: delivery
    annotations:
      example.org/review-cycle: quarterly
    tags:
    - orders
    - dependency
    links:
    - title: Architecture handbook
      url: https://example.org/docs/fulfillment
  spec:
    source: fulfill
    target: order
    accessMode: readWrite
    owner: enterprise-architecture
    system: order-fulfillment
    lifecycle: production
    properties:
      purpose: update-fulfillment-status
```

### [Influence](../templates/dependency/Influence.yaml)

Factor affects achievement of motivation. Rising delivery costs → Faster delivery. `strength` — Qualitative effect on the target (`--`, `-`, `0`, `+`, `++`).

```yaml
- apiVersion: archyaml/v1
  kind: Influence
  metadata:
    name: influence
    title: Rising delivery costs → Faster delivery
    description: Factor affects achievement of motivation.
    labels:
      domain: logistics
      portfolio: delivery
    annotations:
      example.org/review-cycle: quarterly
    tags:
    - orders
    - dependency
    links:
    - title: Architecture handbook
      url: https://example.org/docs/fulfillment
  spec:
    source: cost
    target: speed
    strength: +
    owner: enterprise-architecture
    system: order-fulfillment
    lifecycle: production
    properties:
      rationale: Delays increase the cost of each delivery
```

### [Association](../templates/dependency/Association.yaml)

Connect related concepts with optional source to target direction. Dispatcher → Sales order. `directed` — True for source to target direction (default undirected).

```yaml
- apiVersion: archyaml/v1
  kind: Association
  metadata:
    name: association
    title: Dispatcher → Sales order
    description: Connect related concepts with optional source to target direction.
    labels:
      domain: logistics
      portfolio: delivery
    annotations:
      example.org/review-cycle: quarterly
    tags:
    - orders
    - dependency
    links:
    - title: Architecture handbook
      url: https://example.org/docs/fulfillment
  spec:
    source: dispatcher
    target: order
    directed: true
    owner: enterprise-architecture
    system: order-fulfillment
    lifecycle: production
    properties:
      context: dispatch-queue
```

## dynamic in `relationships`

### [Triggering](../templates/dynamic/Triggering.yaml)

Predecessor initiates successor. Order received → Fulfill order.

```yaml
- apiVersion: archyaml/v1
  kind: Triggering
  metadata:
    name: triggering
    title: Order received → Fulfill order
    description: Predecessor initiates successor.
    labels:
      domain: logistics
      portfolio: delivery
    annotations:
      example.org/review-cycle: quarterly
    tags:
    - orders
    - dynamic
    links:
    - title: Architecture handbook
      url: https://example.org/docs/fulfillment
  spec:
    source: received
    target: fulfill
    owner: fulfillment-operations
    system: order-fulfillment
    lifecycle: production
    properties:
      condition: Payment confirmed
```

### [Flow](../templates/dynamic/Flow.yaml)

Sender transfers something to receiver. Pack order → Ship order. `label` — Item transferred along the flow.

```yaml
- apiVersion: archyaml/v1
  kind: Flow
  metadata:
    name: flow
    title: Pack order → Ship order
    description: Sender transfers something to receiver.
    labels:
      domain: logistics
      portfolio: delivery
    annotations:
      example.org/review-cycle: quarterly
    tags:
    - orders
    - dynamic
    links:
    - title: Architecture handbook
      url: https://example.org/docs/fulfillment
  spec:
    source: pack
    target: ship
    label: Packed goods
    owner: fulfillment-operations
    system: order-fulfillment
    lifecycle: production
    properties:
      unit: parcel
      frequency: per-order
```

## other in `relationships`

### [Specialization](../templates/other/Specialization.yaml)

Specific kind points to general kind. Senior dispatcher → Dispatcher.

```yaml
- apiVersion: archyaml/v1
  kind: Specialization
  metadata:
    name: specialization
    title: Senior dispatcher → Dispatcher
    description: Specific kind points to general kind.
    labels:
      domain: logistics
      portfolio: delivery
    annotations:
      example.org/review-cycle: quarterly
    tags:
    - orders
    - other
    links:
    - title: Architecture handbook
      url: https://example.org/docs/fulfillment
  spec:
    source: senior
    target: dispatcher
    owner: enterprise-architecture
    system: order-fulfillment
    lifecycle: production
    properties:
      additionalAuthority: approve-exceptions
```
