"""Generate individual ArchiMate guides alongside the combined reference."""

SCENARIOS = {
    "Stakeholder": "The operations director reviews delivery times and unit costs each month. Model the director here to capture whose concerns the dispatch redesign must address.",
    "Driver": "The cost per shipment has risen by 12% over a year. That increase is the pressure behind a review of dispatch operations.",
    "Assessment": "A study of dispatch times finds that manual scheduling delays departures. Keep the finding and its supporting evidence together.",
    "Goal": "The delivery team aims to reduce delivery time to 48 hours. Use the target to judge the results of a future change.",
    "Outcome": "In the third quarter of 2026, 96% of orders arrived within two days. The observation period makes the result comparable with the delivery goal.",
    "Principle": "The team agrees to capture shipment information once. Designers can apply this rule whenever a new screen would ask for data already on file.",
    "Requirement": "Customers must receive a notification within five minutes of dispatch. A test can compare the dispatch and notification timestamps.",
    "Constraint": "Customer records must stay in the EU. This limits the regions the team can choose for storage and backups.",
    "Meaning": "The depot uses SHIPPED to mean that the carrier accepted the parcel. Printing a label alone leaves the order at its previous status.",
    "Value": "A customer gains peace of mind by seeing the latest shipment status. A satisfaction score helps the team assess that benefit.",
    "Resource": "The carrier has 24 vehicles available on weekdays. Dispatch planners can allocate that fleet to different delivery routes.",
    "Capability": "The organization wants to improve its ability to manage orders from maturity level 2 to level 4. Several teams and systems contribute to that ability.",
    "ValueStream": "Capture, fulfillment and invoicing carry an order from purchase to payment. Use the stages to discuss where the buyer receives value.",
    "CourseOfAction": "The carrier plans to consolidate shipments over six months to reduce costs by 8%. This records the chosen approach to saving money.",
    "BusinessActor": "The north depot performs dispatch work for its region. It can take on several responsibilities as staffing changes.",
    "BusinessRole": "A dispatcher allocates carriers and confirms departures. Different employees can take this role on successive shifts.",
    "BusinessCollaboration": "The depot and a carrier form an alliance for joint dispatch. Model the alliance when it acts as a participant in its own right.",
    "BusinessInterface": "Customers reach the service desk by phone in English or Dutch. The desk is their point of access to support.",
    "BusinessProcess": "Order receipt starts fulfillment. The process ends when the carrier accepts the parcel, with a target duration of eight hours.",
    "BusinessFunction": "Regional dispatch groups the work of planning routes and capacity for the next seven days. The same planning work supports many orders.",
    "BusinessInteraction": "A customer and a dispatcher negotiate a delivery slot. Both contribute to the agreement on a confirmed time.",
    "BusinessEvent": "Sales records that an order has arrived. This occurrence can trigger the fulfillment process.",
    "BusinessService": "The carrier offers home delivery to households on weekdays. Customers use the service without needing to know how routes are planned.",
    "BusinessObject": "Sales and fulfillment refer to the same sales order by its order number. The business concept can have several digital and printed forms.",
    "Contract": "A carrier agreement sets a 12-month renewal period and a 30-day notice period. Use it to capture the terms governing delivery.",
    "Representation": "An A5 receipt presents order details to the customer. The PDF specifies how those details appear on paper.",
    "Product": "A retailer sells express delivery as a monthly subscription. The subscription combines delivery services and the terms customers accept.",
    "ApplicationComponent": "The tracking backend is a Python application maintained in its own repository. It encapsulates the software that handles tracking requests.",
    "ApplicationCollaboration": "The orders and dispatch applications cooperate through asynchronous integration. Model them together when assigning responsibility for joint behavior.",
    "ApplicationInterface": "Clients reach tracking through an HTTPS endpoint at `/v1/shipments`. An OpenAPI description defines how to call it.",
    "ApplicationFunction": "The tracking backend calculates an estimated arrival time from the route and departure time. The calculation can be reused in several workflows.",
    "ApplicationProcess": "Every 15 minutes, the application synchronizes shipments. The process coordinates the steps and allows up to three retries.",
    "ApplicationInteraction": "Depot and carrier applications exchange shipment manifests over AMQP. The interaction describes the exchange performed jointly by both systems.",
    "ApplicationEvent": "Saving a shipment publishes a notification on `shipments.saved`. Subscribers can react to the saved state.",
    "ApplicationService": "Order tracking lets callers request shipment status. The team describes the service with availability and response-time targets.",
    "DataObject": "The tracking application processes a JSON record for each shipment. The record carries an internal classification and a 90-day retention period.",
    "Node": "The depot server provides eight CPU cores and 32 GiB of memory. Use it as the execution environment for deployed software.",
    "Device": "Warehouse staff use a handheld scanner connected over Wi-Fi. Its asset tag identifies the physical unit.",
    "SystemSoftware": "The server runs Linux from Debian’s stable channel. This software provides the environment in which tracking processes execute.",
    "TechnologyCollaboration": "Three storage replicas operate as a cluster. Two replicas must agree to reach quorum.",
    "TechnologyInterface": "Clients connect to the storage endpoint over HTTPS on port 443. This is the access point for the storage service.",
    "Path": "A redundant 1,000 Mbps uplink connects the depot to remote systems. Model the connection when tracing which sites can exchange data.",
    "CommunicationNetwork": "An Ethernet LAN connects depot devices in a star topology. Model the network when its infrastructure matters to the design.",
    "TechnologyFunction": "Packet filtering applies a default-deny policy and logs dropped packets. This groups the recurring behavior of the network controls.",
    "TechnologyProcess": "The operations team rehearses backup restoration quarterly. The recovery steps have a combined target of 45 minutes.",
    "TechnologyInteraction": "Primary and standby storage systems synchronously replicate blocks. Both systems participate in completing a write.",
    "TechnologyEvent": "Disk usage reaches the configured 98% threshold. This state change can trigger a cleanup or an operator notification.",
    "TechnologyService": "Applications use versioned object storage. The storage team can change the underlying cluster while preserving that service.",
    "Artifact": "The scanner firmware image is a binary file released as version 2.1.0. Technicians deploy that specific image to devices.",
    "Equipment": "A sorting belt handles up to 1,200 parcels per hour. Its maintenance interval affects depot capacity planning.",
    "Facility": "The distribution center provides 8,500 square meters of space and 12 loading bays for handling shipments.",
    "DistributionNetwork": "A rail network carries freight between the Amsterdam and Rotterdam terminals. Use it to show how physical goods move between sites.",
    "Material": "The depot consumes packing paper measured in kilograms. Its recycled content is a property of the material.",
    "WorkPackage": "The team budgets €45,000 to deploy tracking between March and May 2026. The work package groups the tasks within that scope.",
    "Deliverable": "The deployment team hands over release package 1.0 for pilot sign-off. The package is the result reviewed for acceptance.",
    "ImplementationEvent": "Pilot completion marks the point when rollout planning can begin. The team schedules the milestone for 31 May 2026.",
    "Plateau": "From June 2026, automated dispatch becomes the depot’s operating baseline. Use this state to compare the architecture before and after rollout.",
    "Gap": "The manual dispatch baseline lacks the tracking integration needed for automated dispatch. Record the missing integration to explain what must change.",
    "Grouping": "The dispatch domain collects concepts under shared responsibility. A process, a role and an application can belong to the same group.",
    "Location": "Amsterdam identifies where depot activity takes place. The city supplies geographic context for several facilities.",
    "AndJunction": "Dispatch waits for both inventory and payment checks. The two incoming branches must participate before the process continues.",
    "OrJunction": "Dispatch can select one or more eligible carriers. At least one outgoing branch must participate, and several may proceed together.",
    "Composition": "Packing is an integral step of order fulfillment. Start at the whole process and point to its constituent step.",
    "Aggregation": "Regional operations groups the north depot with other sites. The depot can still be described independently of this grouping.",
    "Assignment": "The north depot takes on the dispatcher role during the weekday shift. The actor is the source and the responsibility is the target.",
    "Realization": "Calculating arrival times implements part of the order tracking service. Start at the calculation and point to the service it helps deliver.",
    "Serving": "The fulfillment process uses order tracking to answer delivery questions. Draw the link from the tracking service to the process that uses it.",
    "Access": "Fulfillment reads the sales order and updates its status. The example uses `readWrite` to capture both operations.",
    "Influence": "Rising delivery costs increase pressure to deliver faster because delays add expense. The example records a positive influence with `+`.",
    "Association": "The dispatch queue links a dispatcher to a sales order. This example gives the link a direction without asserting that the dispatcher edits the order.",
    "Triggering": "Receipt of an order starts fulfillment once payment is confirmed. The event precedes the process it triggers.",
    "Flow": "Packing passes a parcel to shipping. The label identifies the packed goods that move between the two processes.",
    "Specialization": "A senior dispatcher has the responsibilities of a dispatcher and can also approve exceptions. Start with the more specific role.",
}


def guide(context, item, path, snippet):
    kind = context["kind"]
    category = context["category"]
    contrast = context["contrast"]
    name = item["metadata"]["name"]
    parts = [
        f"# {context['label']}",
        f"[All kinds](../README.md) · [YAML template](../../../{path}) · [Resource fields](../../resources.md)",
        f"**{kind}** · ArchiMate {context['version']} {category} · `{context['group']}`",
        context["definition"],
        "## When to use it",
        context["question"],
        f"**Related kind** · [{contrast}](../{contrast}/README.md) — {context['contrastDefinition']}",
        "## Example",
        SCENARIOS[kind],
    ]
    if category == "relationship":
        table = [
            "| Field | Role | Example endpoint | Kind |",
            "| --- | --- | --- | --- |",
        ]
        for key in ("source", "target"):
            endpoint = context["example"][key]
            target = endpoint["kind"]
            ref = item["spec"][key]
            table.append(
                f"| `spec.{key}` | {context[key + 'Role']} | [{endpoint['title']}](../../../tests/fixtures/relationship-elements/{ref}.yaml) (`{ref}`) | [{target}](../{target}/README.md) |"
            )
        parts.append("\n".join(table))
        for field, info in context["attributes"].items():
            text = f"`spec.{field}` — {info['description']}."
            if "enum" in info:
                text += (
                    " Allowed values are "
                    + ", ".join(f"`{v}`" for v in info["enum"])
                    + "."
                )
            parts.append(text)
        parts.append(
            f"Add the list item to `spec.relationships` in your manifest, as in the [complete relationship example](../../../tests/fixtures/relationships.yaml). Use endpoint IDs without the `.yaml` extension. Show the link in a view with `ref: {name}` in `edges` and include both endpoints in `nodes`."
        )
    else:
        parts.append(
            f"Save this resource as `{name}.yaml` in the directory named by `spec.elements`. Add `{name}.yaml` to a view’s `nodes` and use `{name}` as the ID in relationships."
        )
        if category == "connector":
            parts.append(
                "Connect at least two relationships of the same kind to the junction before validating the project."
            )
    parts.extend(
        [
            f"```yaml\n{snippet}```",
            "## Adapt the template",
            "Choose a unique `metadata.name` and a descriptive `metadata.title`. Replace the sample owner, labels, links and `spec.properties` with project data or remove the optional fields.",
            f"```sh\narchiyaml describe {kind}\narchiyaml template {kind} --output {name}.yaml\n```",
            "Run the commands in a scratch directory with the [CLI installed](../../installation.md#install-the-cli). The template command creates a new file and refuses to overwrite an existing one.",
            f"[Vocabulary source](../../sources.md#kind-definitions-and-provenance) · The Open Group, N221, p. {context['source']['page']}.",
        ]
    )
    return "\n\n".join(parts) + "\n"
