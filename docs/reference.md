# ArchiMate 3.2 type reference

Generated from [catalog.yaml](../catalog.yaml). See [verification notes](sources.md).

Copy each list item into the indicated array. Give each concept a unique stable `id`. Keep the listed `type` and organizational `group`. Set `name` to a display label (optional on links and junctions). Add optional `description` text and a `properties` object for custom data.

Relationships point from `source` to `target` by ID. Undirected Association has no semantic order. The examples share these endpoint elements.

```yaml
elements:
- id: fulfill
  group: business
  type: BusinessProcess
  name: Fulfill order
- id: pack
  group: business
  type: BusinessProcess
  name: Pack order
- id: ship
  group: business
  type: BusinessProcess
  name: Ship order
- id: team
  group: business
  type: BusinessActor
  name: Regional operations
- id: depot
  group: business
  type: BusinessActor
  name: North depot
- id: dispatcher
  group: business
  type: BusinessRole
  name: Dispatcher
- id: senior
  group: business
  type: BusinessRole
  name: Senior dispatcher
- id: compute
  group: application
  type: ApplicationFunction
  name: Compute arrival time
- id: tracking
  group: application
  type: ApplicationService
  name: Order tracking
- id: order
  group: business
  type: BusinessObject
  name: Sales order
- id: cost
  group: motivation
  type: Driver
  name: Rising delivery costs
- id: speed
  group: motivation
  type: Goal
  name: Faster delivery
- id: received
  group: business
  type: BusinessEvent
  name: Order received
```

## motivation in `elements`

### [Stakeholder](../templates/motivation/Stakeholder.yaml)

Party with an interest in the architecture.

```yaml
- id: stakeholder
  type: Stakeholder
  group: motivation
  name: Operations director
```

### [Driver](../templates/motivation/Driver.yaml)

Condition that motivates change.

```yaml
- id: driver
  type: Driver
  group: motivation
  name: Rising delivery costs
```

### [Assessment](../templates/motivation/Assessment.yaml)

Finding about a driver.

```yaml
- id: assessment
  type: Assessment
  group: motivation
  name: Manual dispatch causes delays
```

### [Goal](../templates/motivation/Goal.yaml)

Desired future state.

```yaml
- id: goal
  type: Goal
  group: motivation
  name: Faster delivery
```

### [Outcome](../templates/motivation/Outcome.yaml)

Concrete result.

```yaml
- id: outcome
  type: Outcome
  group: motivation
  name: Orders delivered within two days
```

### [Principle](../templates/motivation/Principle.yaml)

General rule for decisions.

```yaml
- id: principle
  type: Principle
  group: motivation
  name: Capture information once
```

### [Requirement](../templates/motivation/Requirement.yaml)

Specific need to satisfy.

```yaml
- id: requirement
  type: Requirement
  group: motivation
  name: Send dispatch notifications
```

### [Constraint](../templates/motivation/Constraint.yaml)

Restriction on a solution.

```yaml
- id: constraint
  type: Constraint
  group: motivation
  name: No customer data outside the EU
```

### [Meaning](../templates/motivation/Meaning.yaml)

Interpretation in context.

```yaml
- id: meaning
  type: Meaning
  group: motivation
  name: Shipped means carrier accepted
```

### [Value](../templates/motivation/Value.yaml)

Perceived benefit or worth.

```yaml
- id: value
  type: Value
  group: motivation
  name: Peace of mind
```

## strategy in `elements`

### [Resource](../templates/strategy/Resource.yaml)

Asset under organizational control.

```yaml
- id: resource
  type: Resource
  group: strategy
  name: Carrier fleet
```

### [Capability](../templates/strategy/Capability.yaml)

Ability to perform.

```yaml
- id: capability
  type: Capability
  group: strategy
  name: Order management
```

### [ValueStream](../templates/strategy/ValueStream.yaml)

Stages creating value.

```yaml
- id: value-stream
  type: ValueStream
  group: strategy
  name: Order to cash
```

### [CourseOfAction](../templates/strategy/CourseOfAction.yaml)

Approach to a goal.

```yaml
- id: course-of-action
  type: CourseOfAction
  group: strategy
  name: Consolidate shipments
```

## business in `elements`

### [BusinessActor](../templates/business/BusinessActor.yaml)

Entity that performs business behavior.

```yaml
- id: business-actor
  type: BusinessActor
  group: business
  name: North depot
```

### [BusinessRole](../templates/business/BusinessRole.yaml)

Responsibility for business behavior.

```yaml
- id: business-role
  type: BusinessRole
  group: business
  name: Dispatcher
```

### [BusinessCollaboration](../templates/business/BusinessCollaboration.yaml)

Business participants working together.

```yaml
- id: business-collaboration
  type: BusinessCollaboration
  group: business
  name: Carrier alliance
```

### [BusinessInterface](../templates/business/BusinessInterface.yaml)

Point of access to business services.

```yaml
- id: business-interface
  type: BusinessInterface
  group: business
  name: Service desk
```

### [BusinessProcess](../templates/business/BusinessProcess.yaml)

Sequence producing a business result.

```yaml
- id: business-process
  type: BusinessProcess
  group: business
  name: Fulfill order
```

### [BusinessFunction](../templates/business/BusinessFunction.yaml)

Behavior grouped by business criteria.

```yaml
- id: business-function
  type: BusinessFunction
  group: business
  name: Logistics planning
```

### [BusinessInteraction](../templates/business/BusinessInteraction.yaml)

Collective business behavior.

```yaml
- id: business-interaction
  type: BusinessInteraction
  group: business
  name: Negotiate delivery slot
```

### [BusinessEvent](../templates/business/BusinessEvent.yaml)

Business state change.

```yaml
- id: business-event
  type: BusinessEvent
  group: business
  name: Order received
```

### [BusinessService](../templates/business/BusinessService.yaml)

Exposed business behavior.

```yaml
- id: business-service
  type: BusinessService
  group: business
  name: Home delivery
```

### [BusinessObject](../templates/business/BusinessObject.yaml)

Business domain concept.

```yaml
- id: business-object
  type: BusinessObject
  group: business
  name: Sales order
```

### [Contract](../templates/business/Contract.yaml)

Agreement specifying rights and obligations.

```yaml
- id: contract
  type: Contract
  group: business
  name: Carrier agreement
```

### [Representation](../templates/business/Representation.yaml)

Perceptible form of information.

```yaml
- id: representation
  type: Representation
  group: business
  name: Printed receipt
```

### [Product](../templates/business/Product.yaml)

Coherent offering with an agreement.

```yaml
- id: product
  type: Product
  group: business
  name: Express delivery subscription
```

## application in `elements`

### [ApplicationComponent](../templates/application/ApplicationComponent.yaml)

Modular application unit.

```yaml
- id: application-component
  type: ApplicationComponent
  group: application
  name: Tracking backend
```

### [ApplicationCollaboration](../templates/application/ApplicationCollaboration.yaml)

Cooperating application components.

```yaml
- id: application-collaboration
  type: ApplicationCollaboration
  group: application
  name: Dispatch integration
```

### [ApplicationInterface](../templates/application/ApplicationInterface.yaml)

Access point for application services.

```yaml
- id: application-interface
  type: ApplicationInterface
  group: application
  name: Tracking API
```

### [ApplicationFunction](../templates/application/ApplicationFunction.yaml)

Automated behavior of a component.

```yaml
- id: application-function
  type: ApplicationFunction
  group: application
  name: Compute arrival time
```

### [ApplicationProcess](../templates/application/ApplicationProcess.yaml)

Sequence of application behaviors.

```yaml
- id: application-process
  type: ApplicationProcess
  group: application
  name: Synchronize shipments
```

### [ApplicationInteraction](../templates/application/ApplicationInteraction.yaml)

Collective application behavior.

```yaml
- id: application-interaction
  type: ApplicationInteraction
  group: application
  name: Exchange manifests
```

### [ApplicationEvent](../templates/application/ApplicationEvent.yaml)

Application state change.

```yaml
- id: application-event
  type: ApplicationEvent
  group: application
  name: Shipment saved
```

### [ApplicationService](../templates/application/ApplicationService.yaml)

Exposed application behavior.

```yaml
- id: application-service
  type: ApplicationService
  group: application
  name: Order tracking
```

### [DataObject](../templates/application/DataObject.yaml)

Data structured for automated processing.

```yaml
- id: data-object
  type: DataObject
  group: application
  name: Tracking record
```

## technology in `elements`

### [Node](../templates/technology/Node.yaml)

Computational or physical host.

```yaml
- id: node
  type: Node
  group: technology
  name: Depot server
```

### [Device](../templates/technology/Device.yaml)

Physical IT resource.

```yaml
- id: device
  type: Device
  group: technology
  name: Handheld scanner
```

### [SystemSoftware](../templates/technology/SystemSoftware.yaml)

Software environment for execution or storage.

```yaml
- id: system-software
  type: SystemSoftware
  group: technology
  name: Linux
```

### [TechnologyCollaboration](../templates/technology/TechnologyCollaboration.yaml)

Cooperating technology structures.

```yaml
- id: technology-collaboration
  type: TechnologyCollaboration
  group: technology
  name: Storage cluster
```

### [TechnologyInterface](../templates/technology/TechnologyInterface.yaml)

Access point for technology services.

```yaml
- id: technology-interface
  type: TechnologyInterface
  group: technology
  name: Storage endpoint
```

### [Path](../templates/technology/Path.yaml)

Link for exchanging data or material.

```yaml
- id: path
  type: Path
  group: technology
  name: Depot uplink
```

### [CommunicationNetwork](../templates/technology/CommunicationNetwork.yaml)

Infrastructure for transmitting data.

```yaml
- id: communication-network
  type: CommunicationNetwork
  group: technology
  name: Depot LAN
```

### [TechnologyFunction](../templates/technology/TechnologyFunction.yaml)

Grouped technology behavior.

```yaml
- id: technology-function
  type: TechnologyFunction
  group: technology
  name: Packet filtering
```

### [TechnologyProcess](../templates/technology/TechnologyProcess.yaml)

Sequence of technology behaviors.

```yaml
- id: technology-process
  type: TechnologyProcess
  group: technology
  name: Restore backup
```

### [TechnologyInteraction](../templates/technology/TechnologyInteraction.yaml)

Collective technology behavior.

```yaml
- id: technology-interaction
  type: TechnologyInteraction
  group: technology
  name: Replicate blocks
```

### [TechnologyEvent](../templates/technology/TechnologyEvent.yaml)

Technology state change.

```yaml
- id: technology-event
  type: TechnologyEvent
  group: technology
  name: Disk full
```

### [TechnologyService](../templates/technology/TechnologyService.yaml)

Exposed technology behavior.

```yaml
- id: technology-service
  type: TechnologyService
  group: technology
  name: Object storage
```

### [Artifact](../templates/technology/Artifact.yaml)

Concrete piece of data used or produced by IT.

```yaml
- id: artifact
  type: Artifact
  group: technology
  name: Scanner firmware image
```

## physical in `elements`

### [Equipment](../templates/physical/Equipment.yaml)

Machine for physical operations.

```yaml
- id: equipment
  type: Equipment
  group: physical
  name: Sorting belt
```

### [Facility](../templates/physical/Facility.yaml)

Physical environment for activities.

```yaml
- id: facility
  type: Facility
  group: physical
  name: Distribution center
```

### [DistributionNetwork](../templates/physical/DistributionNetwork.yaml)

Infrastructure transporting physical matter.

```yaml
- id: distribution-network
  type: DistributionNetwork
  group: physical
  name: Rail network
```

### [Material](../templates/physical/Material.yaml)

Physical matter or energy.

```yaml
- id: material
  type: Material
  group: physical
  name: Packing paper
```

## implementation_migration in `elements`

### [WorkPackage](../templates/implementation_migration/WorkPackage.yaml)

Bounded set of implementation tasks.

```yaml
- id: work-package
  type: WorkPackage
  group: implementation_migration
  name: Deploy tracking
```

### [Deliverable](../templates/implementation_migration/Deliverable.yaml)

Precisely defined work result.

```yaml
- id: deliverable
  type: Deliverable
  group: implementation_migration
  name: Release package
```

### [ImplementationEvent](../templates/implementation_migration/ImplementationEvent.yaml)

State change during implementation.

```yaml
- id: implementation-event
  type: ImplementationEvent
  group: implementation_migration
  name: Pilot completed
```

### [Plateau](../templates/implementation_migration/Plateau.yaml)

Relatively stable architecture state.

```yaml
- id: plateau
  type: Plateau
  group: implementation_migration
  name: Automated dispatch baseline
```

### [Gap](../templates/implementation_migration/Gap.yaml)

Difference between plateaus.

```yaml
- id: gap
  type: Gap
  group: implementation_migration
  name: Missing tracking integration
```

## composite in `elements`

### [Grouping](../templates/composite/Grouping.yaml)

Concepts collected by a shared characteristic.

```yaml
- id: grouping
  type: Grouping
  group: composite
  name: Dispatch domain
```

### [Location](../templates/composite/Location.yaml)

Place or position.

```yaml
- id: location
  type: Location
  group: composite
  name: Amsterdam
```

## connector in `elements`

### [AndJunction](../templates/connector/AndJunction.yaml)

Join or split involving all branches.

```yaml
- id: and-junction
  type: AndJunction
  group: connector
  name: Parallel checks
```

### [OrJunction](../templates/connector/OrJunction.yaml)

Join or split involving one or more branches.

```yaml
- id: or-junction
  type: OrJunction
  group: connector
  name: Eligible carriers
```

## structural in `relationships`

### [Composition](../templates/structural/Composition.yaml)

Whole owns part. Fulfill order → Pack order.

```yaml
- id: composition
  type: Composition
  source: fulfill
  target: pack
```

### [Aggregation](../templates/structural/Aggregation.yaml)

Collection groups independent member. Regional operations → North depot.

```yaml
- id: aggregation
  type: Aggregation
  source: team
  target: depot
```

### [Assignment](../templates/structural/Assignment.yaml)

Performer takes on responsibility. North depot → Dispatcher.

```yaml
- id: assignment
  type: Assignment
  source: depot
  target: dispatcher
```

### [Realization](../templates/structural/Realization.yaml)

Implementation makes abstraction possible. Compute arrival time → Order tracking.

```yaml
- id: realization
  type: Realization
  source: compute
  target: tracking
```

## dependency in `relationships`

### [Serving](../templates/dependency/Serving.yaml)

Provider supports consumer. Order tracking → Fulfill order.

```yaml
- id: serving
  type: Serving
  source: tracking
  target: fulfill
```

### [Access](../templates/dependency/Access.yaml)

Accessor uses passive object. Fulfill order → Sales order. `accessMode` — How the source uses the target (`read`, `write`, `readWrite`, `unspecified`).

```yaml
- id: access
  type: Access
  source: fulfill
  target: order
  accessMode: readWrite
```

### [Influence](../templates/dependency/Influence.yaml)

Factor affects achievement of motivation. Rising delivery costs → Faster delivery. `strength` — Qualitative effect on the target (`--`, `-`, `0`, `+`, `++`).

```yaml
- id: influence
  type: Influence
  source: cost
  target: speed
  strength: +
```

### [Association](../templates/dependency/Association.yaml)

Connect related concepts with optional source to target direction. Dispatcher → Sales order. `directed` — True for source to target direction (default undirected).

```yaml
- id: association
  type: Association
  source: dispatcher
  target: order
  directed: true
```

## dynamic in `relationships`

### [Triggering](../templates/dynamic/Triggering.yaml)

Predecessor initiates successor. Order received → Fulfill order.

```yaml
- id: triggering
  type: Triggering
  source: received
  target: fulfill
```

### [Flow](../templates/dynamic/Flow.yaml)

Sender transfers something to receiver. Pack order → Ship order. `label` — Item transferred along the flow.

```yaml
- id: flow
  type: Flow
  source: pack
  target: ship
  label: Packed goods
```

## other in `relationships`

### [Specialization](../templates/other/Specialization.yaml)

Specific kind points to general kind. Senior dispatcher → Dispatcher.

```yaml
- id: specialization
  type: Specialization
  source: senior
  target: dispatcher
```
