# ArchiMate examples

Choose a kind to see its definition, modeling guidance and a worked YAML example. The examples follow an order from purchase through dispatch and delivery.

[Elements](#elements) · [Junctions](#junctions) · [Relationships](#relationships) · [Combined reference](../reference.md) · [Resource fields](../resources.md)

## Elements

### Motivation

| Kind | Modeling question | Example |
| --- | --- | --- |
| [Stakeholder](Stakeholder/README.md) | Whose concerns should guide the change? | [Operations director](Stakeholder/README.md#example) |
| [Driver](Driver/README.md) | What is prompting the organization to act? | [Rising delivery costs](Driver/README.md#example) |
| [Assessment](Assessment/README.md) | What did analysis of the current situation reveal? | [Manual dispatch causes delays](Assessment/README.md#example) |
| [Goal](Goal/README.md) | What should the organization achieve? | [Faster delivery](Goal/README.md#example) |
| [Outcome](Outcome/README.md) | What effect would we expect or observe? | [Orders delivered within two days](Outcome/README.md#example) |
| [Principle](Principle/README.md) | Which rule should guide every design in scope? | [Capture information once](Principle/README.md#example) |
| [Requirement](Requirement/README.md) | What must this system provide or satisfy? | [Send dispatch notifications](Requirement/README.md#example) |
| [Constraint](Constraint/README.md) | Which options or conditions are ruled out? | [No customer data outside the EU](Constraint/README.md#example) |
| [Meaning](Meaning/README.md) | What does this term signify to this audience? | [Shipped means carrier accepted](Meaning/README.md#example) |
| [Value](Value/README.md) | Why is this result valuable to its recipient? | [Peace of mind](Value/README.md#example) |

### Strategy

| Kind | Modeling question | Example |
| --- | --- | --- |
| [Resource](Resource/README.md) | What do we have available to use? | [Carrier fleet](Resource/README.md#example) |
| [Capability](Capability/README.md) | What can this party or system do? | [Order management](Capability/README.md#example) |
| [ValueStream](ValueStream/README.md) | Through which stages is value created for the recipient? | [Order to cash](ValueStream/README.md#example) |
| [CourseOfAction](CourseOfAction/README.md) | How will the organization use its abilities and assets to reach the goal? | [Consolidate shipments](CourseOfAction/README.md#example) |

### Business

| Kind | Modeling question | Example |
| --- | --- | --- |
| [BusinessActor](BusinessActor/README.md) | Who performs the work? | [North depot](BusinessActor/README.md#example) |
| [BusinessRole](BusinessRole/README.md) | In what capacity does the actor participate? | [Dispatcher](BusinessRole/README.md#example) |
| [BusinessCollaboration](BusinessCollaboration/README.md) | Which parties form the working partnership? | [Carrier alliance](BusinessCollaboration/README.md#example) |
| [BusinessInterface](BusinessInterface/README.md) | Where or how does the customer access the service? | [Service desk](BusinessInterface/README.md#example) |
| [BusinessProcess](BusinessProcess/README.md) | What happens in sequence to produce the result? | [Fulfill order](BusinessProcess/README.md#example) |
| [BusinessFunction](BusinessFunction/README.md) | Which work belongs together because it uses the same expertise? | [Logistics planning](BusinessFunction/README.md#example) |
| [BusinessInteraction](BusinessInteraction/README.md) | What do the business participants do together? | [Negotiate delivery slot](BusinessInteraction/README.md#example) |
| [BusinessEvent](BusinessEvent/README.md) | What business fact just became true? | [Order received](BusinessEvent/README.md#example) |
| [BusinessService](BusinessService/README.md) | What business behavior can a consumer request or receive? | [Home delivery](BusinessService/README.md#example) |
| [BusinessObject](BusinessObject/README.md) | Which business concept does the work concern? | [Sales order](BusinessObject/README.md#example) |
| [Contract](Contract/README.md) | What terms govern the offering? | [Carrier agreement](Contract/README.md#example) |
| [Representation](Representation/README.md) | How is the business information presented to someone? | [Printed receipt](Representation/README.md#example) |
| [Product](Product/README.md) | What does the customer obtain as one offering? | [Express delivery subscription](Product/README.md#example) |

### Application

| Kind | Modeling question | Example |
| --- | --- | --- |
| [ApplicationComponent](ApplicationComponent/README.md) | Which software unit implements this behavior? | [Tracking backend](ApplicationComponent/README.md#example) |
| [ApplicationCollaboration](ApplicationCollaboration/README.md) | Which application components work as a unit? | [Dispatch integration](ApplicationCollaboration/README.md#example) |
| [ApplicationInterface](ApplicationInterface/README.md) | Through which API, screen or endpoint is functionality reached? | [Tracking API](ApplicationInterface/README.md#example) |
| [ApplicationFunction](ApplicationFunction/README.md) | What does the component do internally? | [Compute arrival time](ApplicationFunction/README.md#example) |
| [ApplicationProcess](ApplicationProcess/README.md) | Which automated steps produce the result and in what order? | [Synchronize shipments](ApplicationProcess/README.md#example) |
| [ApplicationInteraction](ApplicationInteraction/README.md) | What exchange or operation do the components perform jointly? | [Exchange manifests](ApplicationInteraction/README.md#example) |
| [ApplicationEvent](ApplicationEvent/README.md) | What changed in the application? | [Shipment saved](ApplicationEvent/README.md#example) |
| [ApplicationService](ApplicationService/README.md) | What functionality can a user or another system consume? | [Order tracking](ApplicationService/README.md#example) |
| [DataObject](DataObject/README.md) | Which logical data structure does the software process? | [Tracking record](DataObject/README.md#example) |

### Technology

| Kind | Modeling question | Example |
| --- | --- | --- |
| [Node](Node/README.md) | What resource hosts or handles the deployed workload? | [Depot server](Node/README.md#example) |
| [Device](Device/README.md) | Which tangible IT hardware is involved? | [Handheld scanner](Device/README.md#example) |
| [SystemSoftware](SystemSoftware/README.md) | What software provides the operating or execution environment? | [Linux](SystemSoftware/README.md#example) |
| [TechnologyCollaboration](TechnologyCollaboration/README.md) | Which infrastructure resources cooperate as a unit? | [Storage cluster](TechnologyCollaboration/README.md#example) |
| [TechnologyInterface](TechnologyInterface/README.md) | Where does the consumer connect to the infrastructure service? | [Storage endpoint](TechnologyInterface/README.md#example) |
| [Path](Path/README.md) | Which participants are connected for exchange? | [Depot uplink](Path/README.md#example) |
| [CommunicationNetwork](CommunicationNetwork/README.md) | What network transports the data? | [Depot LAN](CommunicationNetwork/README.md#example) |
| [TechnologyFunction](TechnologyFunction/README.md) | What operational responsibility does the infrastructure perform? | [Packet filtering](TechnologyFunction/README.md#example) |
| [TechnologyProcess](TechnologyProcess/README.md) | Which infrastructure steps lead to the operational result? | [Restore backup](TechnologyProcess/README.md#example) |
| [TechnologyInteraction](TechnologyInteraction/README.md) | What do the infrastructure resources do together? | [Replicate blocks](TechnologyInteraction/README.md#example) |
| [TechnologyEvent](TechnologyEvent/README.md) | What changed in the infrastructure? | [Disk full](TechnologyEvent/README.md#example) |
| [TechnologyService](TechnologyService/README.md) | What infrastructure functionality can another participant consume? | [Object storage](TechnologyService/README.md#example) |
| [Artifact](Artifact/README.md) | What file, image or other implementation item is built or deployed? | [Scanner firmware image](Artifact/README.md#example) |

### Physical

| Kind | Modeling question | Example |
| --- | --- | --- |
| [Equipment](Equipment/README.md) | Which machine performs the physical work? | [Sorting belt](Equipment/README.md#example) |
| [Facility](Facility/README.md) | What physical structure accommodates the operation? | [Distribution center](Facility/README.md#example) |
| [DistributionNetwork](DistributionNetwork/README.md) | What carries goods or energy between sites? | [Rail network](DistributionNetwork/README.md#example) |
| [Material](Material/README.md) | What substance or energy is handled? | [Packing paper](Material/README.md#example) |

### Implementation and migration

| Kind | Modeling question | Example |
| --- | --- | --- |
| [WorkPackage](WorkPackage/README.md) | What work is budgeted and scheduled to deliver the change? | [Deploy tracking](WorkPackage/README.md#example) |
| [Deliverable](Deliverable/README.md) | What output can be handed over or accepted? | [Release package](Deliverable/README.md#example) |
| [ImplementationEvent](ImplementationEvent/README.md) | What milestone or transition has occurred in the change program? | [Pilot completed](ImplementationEvent/README.md#example) |
| [Plateau](Plateau/README.md) | Which architecture state holds during this period? | [Automated dispatch baseline](Plateau/README.md#example) |
| [Gap](Gap/README.md) | What differs between the baseline and target states? | [Missing tracking integration](Gap/README.md#example) |

### Composite

| Kind | Modeling question | Example |
| --- | --- | --- |
| [Grouping](Grouping/README.md) | What concepts belong together for this analysis? | [Dispatch domain](Grouping/README.md#example) |
| [Location](Location/README.md) | Where is the concept situated or the activity performed? | [Amsterdam](Location/README.md#example) |

## Junctions

| Kind | Modeling question | Example |
| --- | --- | --- |
| [AndJunction](AndJunction/README.md) | Must all branches participate? | [Parallel checks](AndJunction/README.md#example) |
| [OrJunction](OrJunction/README.md) | Can one or several branches participate? | [Eligible carriers](OrJunction/README.md#example) |

## Relationships

### Structural

| Kind | Modeling question | Example |
| --- | --- | --- |
| [Composition](Composition/README.md) | Which concept forms an integral part of this whole? | [Fulfill order → Pack order](Composition/README.md#example) |
| [Aggregation](Aggregation/README.md) | Which members are collected together? | [Regional operations → North depot](Aggregation/README.md#example) |
| [Assignment](Assignment/README.md) | Who performs the work or what hosts the item? | [North depot → Dispatcher](Assignment/README.md#example) |
| [Realization](Realization/README.md) | What concrete implementation makes this abstraction possible? | [Compute arrival time → Order tracking](Realization/README.md#example) |

### Dependency

| Kind | Modeling question | Example |
| --- | --- | --- |
| [Serving](Serving/README.md) | Which provider supports this consumer? | [Order tracking → Fulfill order](Serving/README.md#example) |
| [Access](Access/README.md) | What does the participant read or write? | [Fulfill order → Sales order](Access/README.md#example) |
| [Influence](Influence/README.md) | What affects the attainment of the target? | [Rising delivery costs → Faster delivery](Influence/README.md#example) |
| [Association](Association/README.md) | Is there a relevant link without a more precise relationship type? | [Dispatcher → Sales order](Association/README.md#example) |

### Dynamic

| Kind | Modeling question | Example |
| --- | --- | --- |
| [Triggering](Triggering/README.md) | What starts or precedes the next behavior? | [Order received → Fulfill order](Triggering/README.md#example) |
| [Flow](Flow/README.md) | What is transferred and between whom? | [Pack order → Ship order](Flow/README.md#example) |

### Other

| Kind | Modeling question | Example |
| --- | --- | --- |
| [Specialization](Specialization/README.md) | Which concept is the more specific case? | [Senior dispatcher → Dispatcher](Specialization/README.md#example) |
