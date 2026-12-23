# ArchiMate 3.2 type reference

[Browse individual guides and examples](kinds/README.md). Generated from [catalog.yaml](../src/contract/catalog.yaml). See the [machine-readable kind index](../src/contract/kinds.json) and [verification notes](sources.md).

Save each element or junction as its own file named `<id>.yaml` in the element directory. Copy relationship list items into `relationships`. Set `metadata.name` to a stable ID and edit `metadata.title` for display. See the [resource guide](resources.md) for field meanings and optional example data.

Relationships point from `spec.source` to `spec.target` by ID. Undirected Association has no semantic order. The examples share these endpoint elements.

- [Fulfill order](../tests/fixtures/relationship-elements/fulfill.yaml)

- [Pack order](../tests/fixtures/relationship-elements/pack.yaml)

- [Ship order](../tests/fixtures/relationship-elements/ship.yaml)

- [Regional operations](../tests/fixtures/relationship-elements/team.yaml)

- [North depot](../tests/fixtures/relationship-elements/depot.yaml)

- [Dispatcher](../tests/fixtures/relationship-elements/dispatcher.yaml)

- [Senior dispatcher](../tests/fixtures/relationship-elements/senior.yaml)

- [Compute arrival time](../tests/fixtures/relationship-elements/compute.yaml)

- [Order tracking](../tests/fixtures/relationship-elements/tracking.yaml)

- [Sales order](../tests/fixtures/relationship-elements/order.yaml)

- [Rising delivery costs](../tests/fixtures/relationship-elements/cost.yaml)

- [Faster delivery](../tests/fixtures/relationship-elements/speed.yaml)

- [Order received](../tests/fixtures/relationship-elements/received.yaml)

## motivation in `elements`

### [Stakeholder](kinds/Stakeholder/README.md)

An interest represented by a person, team or organization affected by architectural choices.

Whose concerns should guide the change? Compare [`BusinessActor`](#businessactor). See N221, p. 3.

#### Example

[YAML template](../src/contract/templates/motivation/Stakeholder.yaml) · [Worked example](kinds/Stakeholder/README.md#example)

```yaml
apiVersion: archiyaml/v1
kind: Stakeholder
metadata:
  name: stakeholder
  title: Operations director
  description: An interest represented by a person, team or organization affected
    by architectural choices.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/Stakeholder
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

### [Driver](kinds/Driver/README.md)

A condition inside or outside the organization that creates pressure to set goals or make changes.

What is prompting the organization to act? Compare [`Assessment`](#assessment). See N221, p. 3.

#### Example

[YAML template](../src/contract/templates/motivation/Driver.yaml) · [Worked example](kinds/Driver/README.md#example)

```yaml
apiVersion: archiyaml/v1
kind: Driver
metadata:
  name: driver
  title: Rising delivery costs
  description: A condition inside or outside the organization that creates pressure
    to set goals or make changes.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/Driver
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

### [Assessment](kinds/Assessment/README.md)

A conclusion reached by evaluating the enterprise in light of a driver.

What did analysis of the current situation reveal? Compare [`Driver`](#driver). See N221, p. 3.

#### Example

[YAML template](../src/contract/templates/motivation/Assessment.yaml) · [Worked example](kinds/Assessment/README.md#example)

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

### [Goal](kinds/Goal/README.md)

A direction or future state that stakeholders want the organization to pursue.

What should the organization achieve? Compare [`Outcome`](#outcome). See N221, p. 3.

#### Example

[YAML template](../src/contract/templates/motivation/Goal.yaml) · [Worked example](kinds/Goal/README.md#example)

```yaml
apiVersion: archiyaml/v1
kind: Goal
metadata:
  name: goal
  title: Faster delivery
  description: A direction or future state that stakeholders want the organization
    to pursue.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/Goal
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

### [Outcome](kinds/Outcome/README.md)

A consequence or result of a situation, decision or action, whether intended or incidental.

What effect would we expect or observe? Compare [`Goal`](#goal). See N221, p. 3.

#### Example

[YAML template](../src/contract/templates/motivation/Outcome.yaml) · [Worked example](kinds/Outcome/README.md#example)

```yaml
apiVersion: archiyaml/v1
kind: Outcome
metadata:
  name: outcome
  title: Orders delivered within two days
  description: A consequence or result of a situation, decision or action, whether
    intended or incidental.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/Outcome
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

### [Principle](kinds/Principle/README.md)

A general expectation that guides design decisions across systems in a defined context.

Which rule should guide every design in scope? Compare [`Requirement`](#requirement). See N221, p. 4.

#### Example

[YAML template](../src/contract/templates/motivation/Principle.yaml) · [Worked example](kinds/Principle/README.md#example)

```yaml
apiVersion: archiyaml/v1
kind: Principle
metadata:
  name: principle
  title: Capture information once
  description: A general expectation that guides design decisions across systems in
    a defined context.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/Principle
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

### [Requirement](kinds/Requirement/README.md)

A specific property or behavior needed from a particular system in the architecture.

What must this system provide or satisfy? Compare [`Principle`](#principle). See N221, p. 4.

#### Example

[YAML template](../src/contract/templates/motivation/Requirement.yaml) · [Worked example](kinds/Requirement/README.md#example)

```yaml
apiVersion: archiyaml/v1
kind: Requirement
metadata:
  name: requirement
  title: Send dispatch notifications
  description: A specific property or behavior needed from a particular system in
    the architecture.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/Requirement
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

### [Constraint](kinds/Constraint/README.md)

A boundary on architectural choices, implementation work or the way a solution can be realized.

Which options or conditions are ruled out? Compare [`Requirement`](#requirement). See N221, p. 4.

#### Example

[YAML template](../src/contract/templates/motivation/Constraint.yaml) · [Worked example](kinds/Constraint/README.md#example)

```yaml
apiVersion: archiyaml/v1
kind: Constraint
metadata:
  name: constraint
  title: No customer data outside the EU
  description: A boundary on architectural choices, implementation work or the way
    a solution can be realized.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/Constraint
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

### [Meaning](kinds/Meaning/README.md)

The interpretation or knowledge attached to a concept within a particular context.

What does this term signify to this audience? Compare [`Value`](#value). See N221, p. 4.

#### Example

[YAML template](../src/contract/templates/motivation/Meaning.yaml) · [Worked example](kinds/Meaning/README.md#example)

```yaml
apiVersion: archiyaml/v1
kind: Meaning
metadata:
  name: meaning
  title: Shipped means carrier accepted
  description: The interpretation or knowledge attached to a concept within a particular
    context.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/Meaning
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

### [Value](kinds/Value/README.md)

The worth or usefulness that a party attributes to a concept in context.

Why is this result valuable to its recipient? Compare [`Outcome`](#outcome). See N221, p. 4.

#### Example

[YAML template](../src/contract/templates/motivation/Value.yaml) · [Worked example](kinds/Value/README.md#example)

```yaml
apiVersion: archiyaml/v1
kind: Value
metadata:
  name: value
  title: Peace of mind
  description: The worth or usefulness that a party attributes to a concept in context.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/Value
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

### [Resource](kinds/Resource/README.md)

An asset a person or organization controls and can put to use in pursuit of a strategy.

What do we have available to use? Compare [`Capability`](#capability). See N221, p. 5.

#### Example

[YAML template](../src/contract/templates/strategy/Resource.yaml) · [Worked example](kinds/Resource/README.md#example)

```yaml
apiVersion: archiyaml/v1
kind: Resource
metadata:
  name: resource
  title: Carrier fleet
  description: An asset a person or organization controls and can put to use in pursuit
    of a strategy.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/Resource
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

### [Capability](kinds/Capability/README.md)

An ability possessed by an organization, person or system that can be exercised in different ways.

What can this party or system do? Compare [`BusinessFunction`](#businessfunction). See N221, p. 5.

#### Example

[YAML template](../src/contract/templates/strategy/Capability.yaml) · [Worked example](kinds/Capability/README.md#example)

```yaml
apiVersion: archiyaml/v1
kind: Capability
metadata:
  name: capability
  title: Order management
  description: An ability possessed by an organization, person or system that can
    be exercised in different ways.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/Capability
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

### [ValueStream](kinds/ValueStream/README.md)

A progression of activities whose combined result delivers value to a customer or other stakeholder.

Through which stages is value created for the recipient? Compare [`BusinessProcess`](#businessprocess). See N221, p. 5.

#### Example

[YAML template](../src/contract/templates/strategy/ValueStream.yaml) · [Worked example](kinds/ValueStream/README.md#example)

```yaml
apiVersion: archiyaml/v1
kind: ValueStream
metadata:
  name: value-stream
  title: Order to cash
  description: A progression of activities whose combined result delivers value to
    a customer or other stakeholder.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/ValueStream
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

### [CourseOfAction](kinds/CourseOfAction/README.md)

A strategic approach that arranges resources and capabilities to pursue a goal.

How will the organization use its abilities and assets to reach the goal? Compare [`WorkPackage`](#workpackage). See N221, p. 5.

#### Example

[YAML template](../src/contract/templates/strategy/CourseOfAction.yaml) · [Worked example](kinds/CourseOfAction/README.md#example)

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

## business in `elements`

### [BusinessActor](kinds/BusinessActor/README.md)

A person, organizational unit or other business entity able to carry out business behavior.

Who performs the work? Compare [`BusinessRole`](#businessrole). See N221, p. 6.

#### Example

[YAML template](../src/contract/templates/business/BusinessActor.yaml) · [Worked example](kinds/BusinessActor/README.md#example)

```yaml
apiVersion: archiyaml/v1
kind: BusinessActor
metadata:
  name: business-actor
  title: North depot
  description: A person, organizational unit or other business entity able to carry
    out business behavior.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/BusinessActor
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

### [BusinessRole](kinds/BusinessRole/README.md)

A set of responsibilities or a part in an activity that a business actor can take on.

In what capacity does the actor participate? Compare [`BusinessActor`](#businessactor). See N221, p. 6.

#### Example

[YAML template](../src/contract/templates/business/BusinessRole.yaml) · [Worked example](kinds/BusinessRole/README.md#example)

```yaml
apiVersion: archiyaml/v1
kind: BusinessRole
metadata:
  name: business-role
  title: Dispatcher
  description: A set of responsibilities or a part in an activity that a business
    actor can take on.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/BusinessRole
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

### [BusinessCollaboration](kinds/BusinessCollaboration/README.md)

Two or more business participants organized to perform behavior together.

Which parties form the working partnership? Compare [`BusinessInteraction`](#businessinteraction). See N221, p. 6.

#### Example

[YAML template](../src/contract/templates/business/BusinessCollaboration.yaml) · [Worked example](kinds/BusinessCollaboration/README.md#example)

```yaml
apiVersion: archiyaml/v1
kind: BusinessCollaboration
metadata:
  name: business-collaboration
  title: Carrier alliance
  description: Two or more business participants organized to perform behavior together.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/BusinessCollaboration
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

### [BusinessInterface](kinds/BusinessInterface/README.md)

A channel or contact point through which consumers reach a business service.

Where or how does the customer access the service? Compare [`BusinessService`](#businessservice). See N221, p. 6.

#### Example

[YAML template](../src/contract/templates/business/BusinessInterface.yaml) · [Worked example](kinds/BusinessInterface/README.md#example)

```yaml
apiVersion: archiyaml/v1
kind: BusinessInterface
metadata:
  name: business-interface
  title: Service desk
  description: A channel or contact point through which consumers reach a business
    service.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/BusinessInterface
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

### [BusinessProcess](kinds/BusinessProcess/README.md)

An ordered set of business activities organized around producing a particular business result.

What happens in sequence to produce the result? Compare [`BusinessFunction`](#businessfunction). See N221, p. 6.

#### Example

[YAML template](../src/contract/templates/business/BusinessProcess.yaml) · [Worked example](kinds/BusinessProcess/README.md#example)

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

### [BusinessFunction](kinds/BusinessFunction/README.md)

Business activities grouped by a shared criterion such as skills, resources or organizational responsibility.

Which work belongs together because it uses the same expertise? Compare [`BusinessProcess`](#businessprocess). See N221, p. 6.

#### Example

[YAML template](../src/contract/templates/business/BusinessFunction.yaml) · [Worked example](kinds/BusinessFunction/README.md#example)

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

### [BusinessInteraction](kinds/BusinessInteraction/README.md)

Business behavior carried out jointly by multiple actors, roles or collaborations.

What do the business participants do together? Compare [`BusinessCollaboration`](#businesscollaboration). See N221, p. 7.

#### Example

[YAML template](../src/contract/templates/business/BusinessInteraction.yaml) · [Worked example](kinds/BusinessInteraction/README.md#example)

```yaml
apiVersion: archiyaml/v1
kind: BusinessInteraction
metadata:
  name: business-interaction
  title: Negotiate delivery slot
  description: Business behavior carried out jointly by multiple actors, roles or
    collaborations.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/BusinessInteraction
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

### [BusinessEvent](kinds/BusinessEvent/README.md)

A change in a business situation that matters to the organization.

What business fact just became true? Compare [`BusinessProcess`](#businessprocess). See N221, p. 7.

#### Example

[YAML template](../src/contract/templates/business/BusinessEvent.yaml) · [Worked example](kinds/BusinessEvent/README.md#example)

```yaml
apiVersion: archiyaml/v1
kind: BusinessEvent
metadata:
  name: business-event
  title: Order received
  description: A change in a business situation that matters to the organization.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/BusinessEvent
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

### [BusinessService](kinds/BusinessService/README.md)

Defined business behavior made available by an actor, role or collaboration to its environment.

What business behavior can a consumer request or receive? Compare [`BusinessInterface`](#businessinterface). See N221, p. 7.

#### Example

[YAML template](../src/contract/templates/business/BusinessService.yaml) · [Worked example](kinds/BusinessService/README.md#example)

```yaml
apiVersion: archiyaml/v1
kind: BusinessService
metadata:
  name: business-service
  title: Home delivery
  description: Defined business behavior made available by an actor, role or collaboration
    to its environment.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/BusinessService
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

### [BusinessObject](kinds/BusinessObject/README.md)

A concept in the business domain that participants reason about or act upon.

Which business concept does the work concern? Compare [`DataObject`](#dataobject). See N221, p. 7.

#### Example

[YAML template](../src/contract/templates/business/BusinessObject.yaml) · [Worked example](kinds/BusinessObject/README.md#example)

```yaml
apiVersion: archiyaml/v1
kind: BusinessObject
metadata:
  name: business-object
  title: Sales order
  description: A concept in the business domain that participants reason about or
    act upon.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/BusinessObject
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

### [Contract](kinds/Contract/README.md)

An agreement defining provider and consumer obligations, rights and terms of interaction for an offering.

What terms govern the offering? Compare [`Product`](#product). See N221, p. 7.

#### Example

[YAML template](../src/contract/templates/business/Contract.yaml) · [Worked example](kinds/Contract/README.md#example)

```yaml
apiVersion: archiyaml/v1
kind: Contract
metadata:
  name: contract
  title: Carrier agreement
  description: An agreement defining provider and consumer obligations, rights and
    terms of interaction for an offering.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/Contract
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

### [Representation](kinds/Representation/README.md)

A form in which information about a business object can be perceived by a person.

How is the business information presented to someone? Compare [`BusinessObject`](#businessobject). See N221, p. 7.

#### Example

[YAML template](../src/contract/templates/business/Representation.yaml) · [Worked example](kinds/Representation/README.md#example)

```yaml
apiVersion: archiyaml/v1
kind: Representation
metadata:
  name: representation
  title: Printed receipt
  description: A form in which information about a business object can be perceived
    by a person.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/Representation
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

### [Product](kinds/Product/README.md)

A bundle of services or other business items offered together to a customer under agreed terms.

What does the customer obtain as one offering? Compare [`BusinessService`](#businessservice). See N221, p. 7.

#### Example

[YAML template](../src/contract/templates/business/Product.yaml) · [Worked example](kinds/Product/README.md#example)

```yaml
apiVersion: archiyaml/v1
kind: Product
metadata:
  name: product
  title: Express delivery subscription
  description: A bundle of services or other business items offered together to a
    customer under agreed terms.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/Product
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

### [ApplicationComponent](kinds/ApplicationComponent/README.md)

A replaceable software module that packages application functionality along implementation boundaries.

Which software unit implements this behavior? Compare [`ApplicationFunction`](#applicationfunction). See N221, p. 8.

#### Example

[YAML template](../src/contract/templates/application/ApplicationComponent.yaml) · [Worked example](kinds/ApplicationComponent/README.md#example)

```yaml
apiVersion: archiyaml/v1
kind: ApplicationComponent
metadata:
  name: application-component
  title: Tracking backend
  description: A replaceable software module that packages application functionality
    along implementation boundaries.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/ApplicationComponent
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

### [ApplicationCollaboration](kinds/ApplicationCollaboration/README.md)

A combination of application participants that cooperate to carry out shared application behavior.

Which application components work as a unit? Compare [`ApplicationInteraction`](#applicationinteraction). See N221, p. 8.

#### Example

[YAML template](../src/contract/templates/application/ApplicationCollaboration.yaml) · [Worked example](kinds/ApplicationCollaboration/README.md#example)

```yaml
apiVersion: archiyaml/v1
kind: ApplicationCollaboration
metadata:
  name: application-collaboration
  title: Dispatch integration
  description: A combination of application participants that cooperate to carry out
    shared application behavior.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/ApplicationCollaboration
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

### [ApplicationInterface](kinds/ApplicationInterface/README.md)

A point where users, other applications or nodes can access application services.

Through which API, screen or endpoint is functionality reached? Compare [`ApplicationService`](#applicationservice). See N221, p. 8.

#### Example

[YAML template](../src/contract/templates/application/ApplicationInterface.yaml) · [Worked example](kinds/ApplicationInterface/README.md#example)

```yaml
apiVersion: archiyaml/v1
kind: ApplicationInterface
metadata:
  name: application-interface
  title: Tracking API
  description: A point where users, other applications or nodes can access application
    services.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/ApplicationInterface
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

### [ApplicationFunction](kinds/ApplicationFunction/README.md)

Automated behavior performed by an application component to carry out a responsibility.

What does the component do internally? Compare [`ApplicationService`](#applicationservice). See N221, p. 8.

#### Example

[YAML template](../src/contract/templates/application/ApplicationFunction.yaml) · [Worked example](kinds/ApplicationFunction/README.md#example)

```yaml
apiVersion: archiyaml/v1
kind: ApplicationFunction
metadata:
  name: application-function
  title: Compute arrival time
  description: Automated behavior performed by an application component to carry out
    a responsibility.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/ApplicationFunction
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

### [ApplicationProcess](kinds/ApplicationProcess/README.md)

A sequence of application activities that produces a particular result.

Which automated steps produce the result and in what order? Compare [`ApplicationFunction`](#applicationfunction). See N221, p. 8.

#### Example

[YAML template](../src/contract/templates/application/ApplicationProcess.yaml) · [Worked example](kinds/ApplicationProcess/README.md#example)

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

### [ApplicationInteraction](kinds/ApplicationInteraction/README.md)

A unit of behavior that two or more application components perform together.

What exchange or operation do the components perform jointly? Compare [`ApplicationCollaboration`](#applicationcollaboration). See N221, p. 8.

#### Example

[YAML template](../src/contract/templates/application/ApplicationInteraction.yaml) · [Worked example](kinds/ApplicationInteraction/README.md#example)

```yaml
apiVersion: archiyaml/v1
kind: ApplicationInteraction
metadata:
  name: application-interaction
  title: Exchange manifests
  description: A unit of behavior that two or more application components perform
    together.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/ApplicationInteraction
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

### [ApplicationEvent](kinds/ApplicationEvent/README.md)

A transition in application state that can be observed or acted upon.

What changed in the application? Compare [`BusinessEvent`](#businessevent). See N221, p. 8.

#### Example

[YAML template](../src/contract/templates/application/ApplicationEvent.yaml) · [Worked example](kinds/ApplicationEvent/README.md#example)

```yaml
apiVersion: archiyaml/v1
kind: ApplicationEvent
metadata:
  name: application-event
  title: Shipment saved
  description: A transition in application state that can be observed or acted upon.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/ApplicationEvent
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

### [ApplicationService](kinds/ApplicationService/README.md)

Defined application behavior made available to consumers independently of the component that implements it or the interface used to reach it.

What functionality can a user or another system consume? Compare [`ApplicationInterface`](#applicationinterface). See N221, p. 8.

#### Example

[YAML template](../src/contract/templates/application/ApplicationService.yaml) · [Worked example](kinds/ApplicationService/README.md#example)

```yaml
apiVersion: archiyaml/v1
kind: ApplicationService
metadata:
  name: application-service
  title: Order tracking
  description: Defined application behavior made available to consumers independently
    of the component that implements it or the interface used to reach it.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/ApplicationService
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

### [DataObject](kinds/DataObject/README.md)

Information arranged in a form that software can process automatically.

Which logical data structure does the software process? Compare [`Artifact`](#artifact). See N221, p. 8.

#### Example

[YAML template](../src/contract/templates/application/DataObject.yaml) · [Worked example](kinds/DataObject/README.md#example)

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

## technology in `elements`

### [Node](kinds/Node/README.md)

A computational or physical resource that hosts, manipulates or interacts with other resources in the technology environment.

What resource hosts or handles the deployed workload? Compare [`Device`](#device). See N221, p. 9.

#### Example

[YAML template](../src/contract/templates/technology/Node.yaml) · [Worked example](kinds/Node/README.md#example)

```yaml
apiVersion: archiyaml/v1
kind: Node
metadata:
  name: node
  title: Depot server
  description: A computational or physical resource that hosts, manipulates or interacts
    with other resources in the technology environment.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/Node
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

### [Device](kinds/Device/README.md)

Physical computing equipment capable of storing or running deployed software and artifacts.

Which tangible IT hardware is involved? Compare [`Equipment`](#equipment). See N221, p. 9.

#### Example

[YAML template](../src/contract/templates/technology/Device.yaml) · [Worked example](kinds/Device/README.md#example)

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

### [SystemSoftware](kinds/SystemSoftware/README.md)

Software that supplies an environment for executing other software or storing and using data.

What software provides the operating or execution environment? Compare [`ApplicationComponent`](#applicationcomponent). See N221, p. 9.

#### Example

[YAML template](../src/contract/templates/technology/SystemSoftware.yaml) · [Worked example](kinds/SystemSoftware/README.md#example)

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

### [TechnologyCollaboration](kinds/TechnologyCollaboration/README.md)

A combination of infrastructure participants organized to perform technology behavior together.

Which infrastructure resources cooperate as a unit? Compare [`TechnologyInteraction`](#technologyinteraction). See N221, p. 9.

#### Example

[YAML template](../src/contract/templates/technology/TechnologyCollaboration.yaml) · [Worked example](kinds/TechnologyCollaboration/README.md#example)

```yaml
apiVersion: archiyaml/v1
kind: TechnologyCollaboration
metadata:
  name: technology-collaboration
  title: Storage cluster
  description: A combination of infrastructure participants organized to perform technology
    behavior together.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/TechnologyCollaboration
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

### [TechnologyInterface](kinds/TechnologyInterface/README.md)

An access point through which a consumer reaches an infrastructure service.

Where does the consumer connect to the infrastructure service? Compare [`TechnologyService`](#technologyservice). See N221, p. 9.

#### Example

[YAML template](../src/contract/templates/technology/TechnologyInterface.yaml) · [Worked example](kinds/TechnologyInterface/README.md#example)

```yaml
apiVersion: archiyaml/v1
kind: TechnologyInterface
metadata:
  name: technology-interface
  title: Storage endpoint
  description: An access point through which a consumer reaches an infrastructure
    service.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/TechnologyInterface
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

### [Path](kinds/Path/README.md)

A connection through which technology participants can exchange data, energy or physical material.

Which participants are connected for exchange? Compare [`CommunicationNetwork`](#communicationnetwork). See N221, p. 9.

#### Example

[YAML template](../src/contract/templates/technology/Path.yaml) · [Worked example](kinds/Path/README.md#example)

```yaml
apiVersion: archiyaml/v1
kind: Path
metadata:
  name: path
  title: Depot uplink
  description: A connection through which technology participants can exchange data,
    energy or physical material.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/Path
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

### [CommunicationNetwork](kinds/CommunicationNetwork/README.md)

The infrastructure and behavior connecting devices or system software to carry and route data.

What network transports the data? Compare [`Path`](#path). See N221, p. 9.

#### Example

[YAML template](../src/contract/templates/technology/CommunicationNetwork.yaml) · [Worked example](kinds/CommunicationNetwork/README.md#example)

```yaml
apiVersion: archiyaml/v1
kind: CommunicationNetwork
metadata:
  name: communication-network
  title: Depot LAN
  description: The infrastructure and behavior connecting devices or system software
    to carry and route data.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/CommunicationNetwork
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

### [TechnologyFunction](kinds/TechnologyFunction/README.md)

A related set of infrastructure operations performed by a technology resource.

What operational responsibility does the infrastructure perform? Compare [`TechnologyService`](#technologyservice). See N221, p. 10.

#### Example

[YAML template](../src/contract/templates/technology/TechnologyFunction.yaml) · [Worked example](kinds/TechnologyFunction/README.md#example)

```yaml
apiVersion: archiyaml/v1
kind: TechnologyFunction
metadata:
  name: technology-function
  title: Packet filtering
  description: A related set of infrastructure operations performed by a technology
    resource.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/TechnologyFunction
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

### [TechnologyProcess](kinds/TechnologyProcess/README.md)

An ordered set of infrastructure activities that produces a defined operational result.

Which infrastructure steps lead to the operational result? Compare [`TechnologyFunction`](#technologyfunction). See N221, p. 10.

#### Example

[YAML template](../src/contract/templates/technology/TechnologyProcess.yaml) · [Worked example](kinds/TechnologyProcess/README.md#example)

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

### [TechnologyInteraction](kinds/TechnologyInteraction/README.md)

An infrastructure operation performed jointly by multiple technology participants.

What do the infrastructure resources do together? Compare [`TechnologyCollaboration`](#technologycollaboration). See N221, p. 10.

#### Example

[YAML template](../src/contract/templates/technology/TechnologyInteraction.yaml) · [Worked example](kinds/TechnologyInteraction/README.md#example)

```yaml
apiVersion: archiyaml/v1
kind: TechnologyInteraction
metadata:
  name: technology-interaction
  title: Replicate blocks
  description: An infrastructure operation performed jointly by multiple technology
    participants.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/TechnologyInteraction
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

### [TechnologyEvent](kinds/TechnologyEvent/README.md)

A transition in the state of infrastructure or its operating environment.

What changed in the infrastructure? Compare [`ApplicationEvent`](#applicationevent). See N221, p. 10.

#### Example

[YAML template](../src/contract/templates/technology/TechnologyEvent.yaml) · [Worked example](kinds/TechnologyEvent/README.md#example)

```yaml
apiVersion: archiyaml/v1
kind: TechnologyEvent
metadata:
  name: technology-event
  title: Disk full
  description: A transition in the state of infrastructure or its operating environment.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/TechnologyEvent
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

### [TechnologyService](kinds/TechnologyService/README.md)

Defined infrastructure behavior offered to consumers through the technology environment.

What infrastructure functionality can another participant consume? Compare [`TechnologyInterface`](#technologyinterface). See N221, p. 10.

#### Example

[YAML template](../src/contract/templates/technology/TechnologyService.yaml) · [Worked example](kinds/TechnologyService/README.md#example)

```yaml
apiVersion: archiyaml/v1
kind: TechnologyService
metadata:
  name: technology-service
  title: Object storage
  description: Defined infrastructure behavior offered to consumers through the technology
    environment.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/TechnologyService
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

### [Artifact](kinds/Artifact/README.md)

A concrete data item used or produced when software is built, deployed or operated.

What file, image or other implementation item is built or deployed? Compare [`DataObject`](#dataobject). See N221, p. 10.

#### Example

[YAML template](../src/contract/templates/technology/Artifact.yaml) · [Worked example](kinds/Artifact/README.md#example)

```yaml
apiVersion: archiyaml/v1
kind: Artifact
metadata:
  name: artifact
  title: Scanner firmware image
  description: A concrete data item used or produced when software is built, deployed
    or operated.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/Artifact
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

### [Equipment](kinds/Equipment/README.md)

A machine, tool or instrument used to handle, transform, move or store physical materials.

Which machine performs the physical work? Compare [`Device`](#device). See N221, p. 11.

#### Example

[YAML template](../src/contract/templates/physical/Equipment.yaml) · [Worked example](kinds/Equipment/README.md#example)

```yaml
apiVersion: archiyaml/v1
kind: Equipment
metadata:
  name: equipment
  title: Sorting belt
  description: A machine, tool or instrument used to handle, transform, move or store
    physical materials.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/Equipment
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

### [Facility](kinds/Facility/README.md)

A physical structure or environment in which resources or activities can be situated.

What physical structure accommodates the operation? Compare [`Location`](#location). See N221, p. 11.

#### Example

[YAML template](../src/contract/templates/physical/Facility.yaml) · [Worked example](kinds/Facility/README.md#example)

```yaml
apiVersion: archiyaml/v1
kind: Facility
metadata:
  name: facility
  title: Distribution center
  description: A physical structure or environment in which resources or activities
    can be situated.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/Facility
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

### [DistributionNetwork](kinds/DistributionNetwork/README.md)

Physical infrastructure used to transport material or energy between places.

What carries goods or energy between sites? Compare [`CommunicationNetwork`](#communicationnetwork). See N221, p. 11.

#### Example

[YAML template](../src/contract/templates/physical/DistributionNetwork.yaml) · [Worked example](kinds/DistributionNetwork/README.md#example)

```yaml
apiVersion: archiyaml/v1
kind: DistributionNetwork
metadata:
  name: distribution-network
  title: Rail network
  description: Physical infrastructure used to transport material or energy between
    places.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/DistributionNetwork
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

### [Material](kinds/Material/README.md)

Physical matter or energy that can be handled, transferred or transformed.

What substance or energy is handled? Compare [`Equipment`](#equipment). See N221, p. 11.

#### Example

[YAML template](../src/contract/templates/physical/Material.yaml) · [Worked example](kinds/Material/README.md#example)

```yaml
apiVersion: archiyaml/v1
kind: Material
metadata:
  name: material
  title: Packing paper
  description: Physical matter or energy that can be handled, transferred or transformed.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/Material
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

### [WorkPackage](kinds/WorkPackage/README.md)

A defined set of implementation activities with a specified result, timeframe and resource limits.

What work is budgeted and scheduled to deliver the change? Compare [`Deliverable`](#deliverable). See N221, p. 12.

#### Example

[YAML template](../src/contract/templates/implementation_migration/WorkPackage.yaml) · [Worked example](kinds/WorkPackage/README.md#example)

```yaml
apiVersion: archiyaml/v1
kind: WorkPackage
metadata:
  name: work-package
  title: Deploy tracking
  description: A defined set of implementation activities with a specified result,
    timeframe and resource limits.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/WorkPackage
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

### [Deliverable](kinds/Deliverable/README.md)

A precisely identified output that a work package must produce.

What output can be handed over or accepted? Compare [`WorkPackage`](#workpackage). See N221, p. 12.

#### Example

[YAML template](../src/contract/templates/implementation_migration/Deliverable.yaml) · [Worked example](kinds/Deliverable/README.md#example)

```yaml
apiVersion: archiyaml/v1
kind: Deliverable
metadata:
  name: deliverable
  title: Release package
  description: A precisely identified output that a work package must produce.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/Deliverable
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

### [ImplementationEvent](kinds/ImplementationEvent/README.md)

A change of state that matters to an implementation or migration effort.

What milestone or transition has occurred in the change program? Compare [`Plateau`](#plateau). See N221, p. 12.

#### Example

[YAML template](../src/contract/templates/implementation_migration/ImplementationEvent.yaml) · [Worked example](kinds/ImplementationEvent/README.md#example)

```yaml
apiVersion: archiyaml/v1
kind: ImplementationEvent
metadata:
  name: implementation-event
  title: Pilot completed
  description: A change of state that matters to an implementation or migration effort.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/ImplementationEvent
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

### [Plateau](kinds/Plateau/README.md)

An architecture configuration that remains relatively stable for a period of time.

Which architecture state holds during this period? Compare [`Gap`](#gap). See N221, p. 12.

#### Example

[YAML template](../src/contract/templates/implementation_migration/Plateau.yaml) · [Worked example](kinds/Plateau/README.md#example)

```yaml
apiVersion: archiyaml/v1
kind: Plateau
metadata:
  name: plateau
  title: Automated dispatch baseline
  description: An architecture configuration that remains relatively stable for a
    period of time.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/Plateau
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

### [Gap](kinds/Gap/README.md)

A stated difference between two relatively stable architecture states.

What differs between the baseline and target states? Compare [`Requirement`](#requirement). See N221, p. 12.

#### Example

[YAML template](../src/contract/templates/implementation_migration/Gap.yaml) · [Worked example](kinds/Gap/README.md#example)

```yaml
apiVersion: archiyaml/v1
kind: Gap
metadata:
  name: gap
  title: Missing tracking integration
  description: A stated difference between two relatively stable architecture states.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/Gap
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

### [Grouping](kinds/Grouping/README.md)

A collection of concepts that share a chosen characteristic and are treated together.

What concepts belong together for this analysis? Compare [`BusinessCollaboration`](#businesscollaboration). See N221, p. 13.

#### Example

[YAML template](../src/contract/templates/composite/Grouping.yaml) · [Worked example](kinds/Grouping/README.md#example)

```yaml
apiVersion: archiyaml/v1
kind: Grouping
metadata:
  name: grouping
  title: Dispatch domain
  description: A collection of concepts that share a chosen characteristic and are
    treated together.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/Grouping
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

### [Location](kinds/Location/README.md)

A conceptual or physical position where structures are situated or behavior occurs.

Where is the concept situated or the activity performed? Compare [`Facility`](#facility). See N221, p. 13.

#### Example

[YAML template](../src/contract/templates/composite/Location.yaml) · [Worked example](kinds/Location/README.md#example)

```yaml
apiVersion: archiyaml/v1
kind: Location
metadata:
  name: location
  title: Amsterdam
  description: A conceptual or physical position where structures are situated or
    behavior occurs.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/Location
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

### [AndJunction](kinds/AndJunction/README.md)

A connector combining or splitting relationships of one type where every participating branch applies.

Must all branches participate? Compare [`OrJunction`](#orjunction). See N221, p. 2.

#### Example

[YAML template](../src/contract/templates/connector/AndJunction.yaml) · [Worked example](kinds/AndJunction/README.md#example)

```yaml
apiVersion: archiyaml/v1
kind: AndJunction
metadata:
  name: and-junction
  title: Parallel checks
  description: A connector combining or splitting relationships of one type where
    every participating branch applies.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/AndJunction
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

### [OrJunction](kinds/OrJunction/README.md)

A connector combining or splitting relationships of one type where at least one branch applies.

Can one or several branches participate? Compare [`AndJunction`](#andjunction). See N221, p. 2.

#### Example

[YAML template](../src/contract/templates/connector/OrJunction.yaml) · [Worked example](kinds/OrJunction/README.md#example)

```yaml
apiVersion: archiyaml/v1
kind: OrJunction
metadata:
  name: or-junction
  title: Eligible carriers
  description: A connector combining or splitting relationships of one type where
    at least one branch applies.
  labels:
    domain: logistics
    portfolio: delivery
  annotations:
    example.org/review-cycle: quarterly
    archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/OrJunction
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

### [Composition](kinds/Composition/README.md)

A whole includes a constituent as an integral part of its structure. Fulfill order → Pack order.

Which concept forms an integral part of this whole? Compare [`Aggregation`](#aggregation). See N221, p. 2.

#### Example

[YAML template](../src/contract/templates/structural/Composition.yaml) · [Worked example](kinds/Composition/README.md#example)

```yaml
- apiVersion: archiyaml/v1
  kind: Composition
  metadata:
    name: composition
    title: Fulfill order → Pack order
    description: A whole includes a constituent as an integral part of its structure.
    labels:
      domain: logistics
      portfolio: delivery
    annotations:
      example.org/review-cycle: quarterly
      archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/Composition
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

### [Aggregation](kinds/Aggregation/README.md)

A collection brings together members that can retain their independent identities. Regional operations → North depot.

Which members are collected together? Compare [`Composition`](#composition). See N221, p. 2.

#### Example

[YAML template](../src/contract/templates/structural/Aggregation.yaml) · [Worked example](kinds/Aggregation/README.md#example)

```yaml
- apiVersion: archiyaml/v1
  kind: Aggregation
  metadata:
    name: aggregation
    title: Regional operations → North depot
    description: A collection brings together members that can retain their independent
      identities.
    labels:
      domain: logistics
      portfolio: delivery
    annotations:
      example.org/review-cycle: quarterly
      archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/Aggregation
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

### [Assignment](kinds/Assignment/README.md)

A participant takes on responsibility for a role, behavior, storage or execution. North depot → Dispatcher.

Who performs the work or what hosts the item? Compare [`Realization`](#realization). See N221, p. 2.

#### Example

[YAML template](../src/contract/templates/structural/Assignment.yaml) · [Worked example](kinds/Assignment/README.md#example)

```yaml
- apiVersion: archiyaml/v1
  kind: Assignment
  metadata:
    name: assignment
    title: North depot → Dispatcher
    description: A participant takes on responsibility for a role, behavior, storage
      or execution.
    labels:
      domain: logistics
      portfolio: delivery
    annotations:
      example.org/review-cycle: quarterly
      archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/Assignment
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

### [Realization](kinds/Realization/README.md)

A concrete concept helps create, maintain or implement a more abstract concept. Compute arrival time → Order tracking.

What concrete implementation makes this abstraction possible? Compare [`Serving`](#serving). See N221, p. 2.

#### Example

[YAML template](../src/contract/templates/structural/Realization.yaml) · [Worked example](kinds/Realization/README.md#example)

```yaml
- apiVersion: archiyaml/v1
  kind: Realization
  metadata:
    name: realization
    title: Compute arrival time → Order tracking
    description: A concrete concept helps create, maintain or implement a more abstract
      concept.
    labels:
      domain: logistics
      portfolio: delivery
    annotations:
      example.org/review-cycle: quarterly
      archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/Realization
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

### [Serving](kinds/Serving/README.md)

A provider makes its functionality available for use by a consumer. Order tracking → Fulfill order.

Which provider supports this consumer? Compare [`Realization`](#realization). See N221, p. 2.

#### Example

[YAML template](../src/contract/templates/dependency/Serving.yaml) · [Worked example](kinds/Serving/README.md#example)

```yaml
- apiVersion: archiyaml/v1
  kind: Serving
  metadata:
    name: serving
    title: Order tracking → Fulfill order
    description: A provider makes its functionality available for use by a consumer.
    labels:
      domain: logistics
      portfolio: delivery
    annotations:
      example.org/review-cycle: quarterly
      archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/Serving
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

### [Access](kinds/Access/README.md)

An active participant or behavior observes or changes passive information or material. Fulfill order → Sales order. `accessMode` — How the source uses the target (`read`, `write`, `readWrite`, `unspecified`).

What does the participant read or write? Compare [`Flow`](#flow). See N221, p. 2.

#### Example

[YAML template](../src/contract/templates/dependency/Access.yaml) · [Worked example](kinds/Access/README.md#example)

```yaml
- apiVersion: archiyaml/v1
  kind: Access
  metadata:
    name: access
    title: Fulfill order → Sales order
    description: An active participant or behavior observes or changes passive information
      or material.
    labels:
      domain: logistics
      portfolio: delivery
    annotations:
      example.org/review-cycle: quarterly
      archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/Access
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

### [Influence](kinds/Influence/README.md)

A factor affects how a motivation element is achieved or implemented. Rising delivery costs → Faster delivery. `strength` — Qualitative effect on the target (`--`, `-`, `0`, `+`, `++`).

What affects the attainment of the target? Compare [`Triggering`](#triggering). See N221, p. 2.

#### Example

[YAML template](../src/contract/templates/dependency/Influence.yaml) · [Worked example](kinds/Influence/README.md#example)

```yaml
- apiVersion: archiyaml/v1
  kind: Influence
  metadata:
    name: influence
    title: Rising delivery costs → Faster delivery
    description: A factor affects how a motivation element is achieved or implemented.
    labels:
      domain: logistics
      portfolio: delivery
    annotations:
      example.org/review-cycle: quarterly
      archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/Influence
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

### [Association](kinds/Association/README.md)

A connection whose meaning is unspecified or is outside the more specific relationship kinds. Dispatcher → Sales order. `directed` — True for source to target direction (default undirected).

Is there a relevant link without a more precise relationship type? Compare [`Serving`](#serving). See N221, p. 2.

#### Example

[YAML template](../src/contract/templates/dependency/Association.yaml) · [Worked example](kinds/Association/README.md#example)

```yaml
- apiVersion: archiyaml/v1
  kind: Association
  metadata:
    name: association
    title: Dispatcher → Sales order
    description: A connection whose meaning is unspecified or is outside the more
      specific relationship kinds.
    labels:
      domain: logistics
      portfolio: delivery
    annotations:
      example.org/review-cycle: quarterly
      archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/Association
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

### [Triggering](kinds/Triggering/README.md)

One occurrence or behavior precedes or causes another in time. Order received → Fulfill order.

What starts or precedes the next behavior? Compare [`Flow`](#flow). See N221, p. 2.

#### Example

[YAML template](../src/contract/templates/dynamic/Triggering.yaml) · [Worked example](kinds/Triggering/README.md#example)

```yaml
- apiVersion: archiyaml/v1
  kind: Triggering
  metadata:
    name: triggering
    title: Order received → Fulfill order
    description: One occurrence or behavior precedes or causes another in time.
    labels:
      domain: logistics
      portfolio: delivery
    annotations:
      example.org/review-cycle: quarterly
      archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/Triggering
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

### [Flow](kinds/Flow/README.md)

Something passes from a sender to a receiver, such as a package, message or payment. Pack order → Ship order. `label` — Item transferred along the flow.

What is transferred and between whom? Compare [`Triggering`](#triggering). See N221, p. 2.

#### Example

[YAML template](../src/contract/templates/dynamic/Flow.yaml) · [Worked example](kinds/Flow/README.md#example)

```yaml
- apiVersion: archiyaml/v1
  kind: Flow
  metadata:
    name: flow
    title: Pack order → Ship order
    description: Something passes from a sender to a receiver, such as a package,
      message or payment.
    labels:
      domain: logistics
      portfolio: delivery
    annotations:
      example.org/review-cycle: quarterly
      archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/Flow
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

### [Specialization](kinds/Specialization/README.md)

A specific concept is a particular kind of a more general concept. Senior dispatcher → Dispatcher.

Which concept is the more specific case? Compare [`Composition`](#composition). See N221, p. 2.

#### Example

[YAML template](../src/contract/templates/other/Specialization.yaml) · [Worked example](kinds/Specialization/README.md#example)

```yaml
- apiVersion: archiyaml/v1
  kind: Specialization
  metadata:
    name: specialization
    title: Senior dispatcher → Dispatcher
    description: A specific concept is a particular kind of a more general concept.
    labels:
      domain: logistics
      portfolio: delivery
    annotations:
      example.org/review-cycle: quarterly
      archiyaml.io/kind-ref: archiyaml://catalog/archimate/3.2/Specialization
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
