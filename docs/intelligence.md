# The Port Azure intelligence exercise

[Open the interactive model](https://endeavoury.github.io/ArchiYAML/) or inspect the [YAML project](../examples/intelligence.yaml). Select any element to read its description, properties and relationships. Each view shares the same underlying records.

A storm has damaged a fictional overseas port. A relief coordinator has until 16:00 Coordinated Universal Time (UTC) to reserve transport. **Can a ship enter and unload within 72 hours?** Entering the channel and unloading cargo require different evidence. The exercise follows what happens when the first reports answer only half of the question.

## Choose an architecture level

| Level | Views | Question |
| --- | ---: | --- |
| [Enterprise](https://endeavoury.github.io/ArchiYAML/#enterprise) | 8 | What public missions, capabilities and goals shape the decision? |
| [Domain](https://endeavoury.github.io/ArchiYAML/#domain) | 12 | Which roles own the work, and what subject areas can they contribute? |
| [Solution](https://endeavoury.github.io/ArchiYAML/#solution) | 7 | Which applications and evidence support the brief? |
| [System](https://endeavoury.github.io/ArchiYAML/#system) | 4 | Where does the portal run and how does it record each edition? |

Select Federal Bureau of Investigation (FBI) in the enterprise directory and follow **Other views** to [Homeland and justice](https://endeavoury.github.io/ArchiYAML/#security). For a trace across all four levels, select All-source assessment in Enterprise architecture. Follow its link to Domain architecture, then Assess port readiness to Solution architecture, then Briefing delivery to System architecture.

## Follow the question through the cycle

The six stages follow the Intelligence Community's [public explanation of its work](https://www.intelligence.gov/how-the-ic-works). Evaluation continues throughout. The return arrow makes the next question visible.

| Stage | Capability | Exercise output |
| --- | --- | --- |
| Planning | Requirements management | [Request](../examples/elements/record-plan.yaml) with deadline and alternatives |
| Collection | Evidence acquisition | [Source register](../examples/elements/record-collect.yaml) identifying reports that repeat one bulletin |
| Processing | Information preparation | [Timeline](../examples/elements/record-process.yaml) distinguishing channel inspection from berth testing |
| Analysis | All-source assessment | [Assessment](../examples/elements/record-analyze.yaml) explaining why entry looks plausible while unloading remains uncertain |
| Dissemination | Product dissemination | [Brief](../examples/elements/record-disseminate.yaml) proposing a fallback reservation |
| Evaluation | Learning and evaluation | [Feedback](../examples/elements/record-evaluate.yaml) requesting the usable berth's unloading rate |

Compare [value stages](https://endeavoury.github.io/ArchiYAML/#value) with [capabilities](https://endeavoury.github.io/ArchiYAML/#capabilities). A stage captures the change for the customer. A capability describes a repeatable ability. A process explains how a role exercises that ability. The [strategy view](https://endeavoury.github.io/ArchiYAML/#strategy) connects regional expertise and independent review to the decision deadline. [Decision and safeguards](https://endeavoury.github.io/ArchiYAML/#purpose) adds the exercise constraints.

## Understand agency roles

[Agency profiles](https://endeavoury.github.io/ArchiYAML/#agencies) summarize selected missions from [the Intelligence Community member directory](https://www.dni.gov/index.php/what-we-do/members-of-the-ic). The [agency capability map](https://endeavoury.github.io/ArchiYAML/#agency-capabilities) interprets those missions for discussion.

The directory covers all 18 members. The four portfolios below are teaching groups for this exercise. Each member has a distinct actor, role, capability and potential contribution.

| Domain | Members | Contributions |
| --- | --- | --- |
| [National intelligence](https://endeavoury.github.io/ArchiYAML/#national) | Office of the Director of National Intelligence (ODNI), Central Intelligence Agency (CIA), National Security Agency (NSA), National Geospatial-Intelligence Agency (NGA), National Reconnaissance Office (NRO) | [Coordination, foreign developments, signals, geography and space reconnaissance](https://endeavoury.github.io/ArchiYAML/#national-reports) |
| [Defense and services](https://endeavoury.github.io/ArchiYAML/#military) | Defense Intelligence Agency (DIA), Army Intelligence, Navy Intelligence, Marine Corps Intelligence, Air Force Intelligence, Space Force Intelligence | [Military and service perspectives](https://endeavoury.github.io/ArchiYAML/#military-reports) |
| [Homeland and justice](https://endeavoury.github.io/ArchiYAML/#security) | Office of Intelligence and Analysis (I&A), United States Coast Guard Intelligence, Federal Bureau of Investigation (FBI), Office of National Security Intelligence (ONSI) | [Homeland, maritime, domestic and trafficking issues](https://endeavoury.github.io/ArchiYAML/#security-reports) |
| [Policy and science](https://endeavoury.github.io/ArchiYAML/#policy) | Bureau of Intelligence and Research (INR), Office of Intelligence and Counterintelligence (IN), Office of Intelligence and Analysis (OIA) | [Diplomatic, energy and financial issues](https://endeavoury.github.io/ArchiYAML/#policy-reports) |

[Community coordination](https://endeavoury.github.io/ArchiYAML/#coordination) shows supporting capabilities. It conveys no chain of command. [Relevant perspectives](https://endeavoury.github.io/ArchiYAML/#perspectives) considers how geography, foreign developments and diplomacy might affect delivery. The scenario assigns no real agency to the exercise. All reports, systems, measures and assignments are fictional.

## Challenge the answer

1. Trace the [handoffs](https://endeavoury.github.io/ArchiYAML/#handoffs) across the [first three stages](https://endeavoury.github.io/ArchiYAML/#sources) and the [last three stages](https://endeavoury.github.io/ArchiYAML/#products).
2. Inspect [evidence provenance](https://endeavoury.github.io/ArchiYAML/#lineage). A syndicated article repeating the bulletin adds no independent confirmation.
3. Compare [competing judgments](https://endeavoury.github.io/ArchiYAML/#challenge-view). A failed load test would undermine the limited-access assessment. The reviewer keeps the alternative visible.
4. Ask what changes if a berth passes the test but can handle only half the cargo. Update the [terminal report](../examples/elements/terminal.yaml) in a local copy. Revise the assessment and brief, then check whether the feedback question has been answered.

## Trace the supporting systems

The [application view](https://endeavoury.github.io/ArchiYAML/#services) connects six fictional components to the services used by each process. [Digital records](https://endeavoury.github.io/ArchiYAML/#information) identifies the fields needed to connect a published edition to its evidence. The [briefing platform](https://endeavoury.github.io/ArchiYAML/#platform) shows where the portal runs. The [roadmap](https://endeavoury.github.io/ArchiYAML/#migration) tests whether reviewers can reproduce both the initial brief and its revision.

For an agent-assisted review, ask “Which records support the port assessment, which application publishes the brief, and which unresolved question could change the decision? Cite element and relationship IDs.” Connect the [local MCP service](mcp.md) to inspect the model programmatically.
