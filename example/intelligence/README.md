# Intelligence Cycle

> **Disclaimer** — This example is based on publicly available, open-source information. Port Azure, its reports and system configurations are fictional. No agency or NATO endorsement is implied.

Select any element and open its **Sources** links. Public references explain missions, methods and software. Links to the original Port Azure model identify invented details such as deadlines, reports and deployment choices.

![Intelligence cycle and supporting capabilities](intelligence.svg)

[Open the interactive model](https://endeavoury.github.io/ArchiYAML/intelligence/) or inspect the [YAML project](intelligence.yaml). Select any element to read its description, properties and relationships. Each view shares the same underlying records.

A storm has damaged a fictional overseas port. A relief coordinator has until 16:00 Coordinated Universal Time (UTC) to reserve transport. **Can a ship enter and unload within 72 hours?** Entering the channel and unloading cargo require different evidence. The exercise follows what happens when the first reports answer only half of the question.

## Follow connections

Select an element and use **Connections** to follow a relationship to its other end. The button names the view that will open. **Other views** keeps the same element selected while changing diagrams.

For example, start in [Intelligence software](https://endeavoury.github.io/ArchiYAML/intelligence/#intelligence-tools). Follow **Esri ArcGIS** to **Map berth access**, then **Observation dataset**. Switch to **Digital records** to see how those observations inform the assessment. The data links describe the fictional exercise.

Every element appears in at least two views. Select an arrow to open either endpoint under **Connections**. Try these paths through the exercise.

| Question | Views to follow |
| --- | --- |
| Which disciplines could inform the decision? | [Disciplines and assessment](https://endeavoury.github.io/ArchiYAML/intelligence/#all-source) connects the collection disciplines to all-source assessment and selected agency capabilities. |
| Why might unloading be delayed? | [Evidence behind the judgments](https://endeavoury.github.io/ArchiYAML/intelligence/#evidence-check) connects the terminal update to both interpretations. Select the update to inspect its provenance. |
| What happens to an unanswered question? | Follow the review register from [Portal pilot and feedback](https://endeavoury.github.io/ArchiYAML/intelligence/#pilot-review) to [From feedback to collection](https://endeavoury.github.io/ArchiYAML/intelligence/#follow-up). |
| How can a reviewer reproduce a brief? | Start with [Review observation sources](https://endeavoury.github.io/ArchiYAML/intelligence/#observation-review), follow Foundry to [Review judgment revisions](https://endeavoury.github.io/ArchiYAML/intelligence/#judgment-review), then follow the judgment register to [Locate a published edition](https://endeavoury.github.io/ArchiYAML/intelligence/#edition-lookup). |

## Choose an architecture level

| Level | Views | Question |
| --- | ---: | --- |
| [Enterprise](https://endeavoury.github.io/ArchiYAML/intelligence/#enterprise) | 14 | What public missions, capabilities and goals shape the decision? |
| [Domain](https://endeavoury.github.io/ArchiYAML/intelligence/#domain) | 21 | Which roles own the work, and what subject areas can they contribute? |
| [Solution](https://endeavoury.github.io/ArchiYAML/intelligence/#solution) | 17 | Which applications and evidence support the brief? |
| [System](https://endeavoury.github.io/ArchiYAML/intelligence/#system) | 18 | Which software supports each decision, and where does the portal run? |

Select Federal Bureau of Investigation (FBI) in the enterprise directory and follow **Other views** to [Homeland and justice](https://endeavoury.github.io/ArchiYAML/intelligence/#security). For a trace across all four levels, select All-source assessment in Enterprise architecture. Follow its link to Domain architecture, then Assess port readiness to Solution architecture, then Briefing delivery to System architecture.

### Recommended ArchiMate views

Search the viewer by view name or viewpoint. For example, search for `Application Cooperation` to compare the application landscape, integration flow and system interfaces. The interfaces and portal components are fictional design choices for this exercise.

| Architecture level | Recommended view | ArchiMate viewpoint |
| --- | --- | --- |
| Enterprise | [Business strategy](https://endeavoury.github.io/ArchiYAML/intelligence/#business-strategy) | Strategy |
| Enterprise | [Business capability map](https://endeavoury.github.io/ArchiYAML/intelligence/#business-capability-map) | Capability Map |
| Enterprise | [Enterprise value streams](https://endeavoury.github.io/ArchiYAML/intelligence/#enterprise-value-streams) | Value Stream |
| Enterprise | [Strategic objectives](https://endeavoury.github.io/ArchiYAML/intelligence/#strategic-objectives) | Goal Realization |
| Enterprise | [Enterprise landscape](https://endeavoury.github.io/ArchiYAML/intelligence/#enterprise-landscape) | Layered |
| Enterprise | [Transformation roadmap](https://endeavoury.github.io/ArchiYAML/intelligence/#transformation-roadmap) | Implementation and Migration |
| Domain | [Domain capability map](https://endeavoury.github.io/ArchiYAML/intelligence/#domain-capability-map) | Capability Map |
| Domain | [Domain business processes](https://endeavoury.github.io/ArchiYAML/intelligence/#domain-business-processes) | Business Process Cooperation |
| Domain | [Domain application landscape](https://endeavoury.github.io/ArchiYAML/intelligence/#domain-application-landscape) | Application Cooperation |
| Domain | [Domain information model](https://endeavoury.github.io/ArchiYAML/intelligence/#domain-information-model) | Information Structure |
| Domain | [Domain services](https://endeavoury.github.io/ArchiYAML/intelligence/#domain-services) | Service Realization |
| Domain | [Domain target architecture](https://endeavoury.github.io/ArchiYAML/intelligence/#domain-target-architecture) | Layered |
| Solution | [Solution context](https://endeavoury.github.io/ArchiYAML/intelligence/#solution-context) | Layered |
| Solution | [Requirements traceability](https://endeavoury.github.io/ArchiYAML/intelligence/#requirements-traceability) | Requirement Realization |
| Solution | [Business-to-application mapping](https://endeavoury.github.io/ArchiYAML/intelligence/#business-to-application-mapping) | Application Usage |
| Solution | [Application integration](https://endeavoury.github.io/ArchiYAML/intelligence/#application-integration) | Application Cooperation |
| Solution | [Solution data model](https://endeavoury.github.io/ArchiYAML/intelligence/#solution-data-model) | Information Structure |
| Solution | [Infrastructure dependencies](https://endeavoury.github.io/ArchiYAML/intelligence/#infrastructure-dependencies) | Technology Usage |
| Solution | [Solution migration](https://endeavoury.github.io/ArchiYAML/intelligence/#solution-migration) | Migration |
| System | [Internal component architecture](https://endeavoury.github.io/ArchiYAML/intelligence/#internal-component-architecture) | Application Structure |
| System | [System interfaces](https://endeavoury.github.io/ArchiYAML/intelligence/#system-interfaces) | Application Cooperation |
| System | [System data structure](https://endeavoury.github.io/ArchiYAML/intelligence/#system-data-structure) | Information Structure |
| System | [Infrastructure architecture](https://endeavoury.github.io/ArchiYAML/intelligence/#infrastructure-architecture) | Technology |
| System | [Deployment architecture](https://endeavoury.github.io/ArchiYAML/intelligence/#deployment-architecture) | Implementation and Deployment |
| System | [Technical service dependencies](https://endeavoury.github.io/ArchiYAML/intelligence/#technical-service-dependencies) | Technology Usage |

## Follow the question through the cycle

The six stages follow the Intelligence Community's [public explanation of its work](https://www.intelligence.gov/how-the-ic-works). Evaluation continues throughout. The return arrow makes the next question visible.

| Stage | Capability | Exercise output |
| --- | --- | --- |
| Planning | Requirements management | [Request](elements/record-plan.yaml) with deadline and alternatives |
| Collection | Evidence acquisition | [Source register](elements/record-collect.yaml) identifying reports that repeat one bulletin |
| Processing | Information preparation | [Timeline](elements/record-process.yaml) distinguishing channel inspection from berth testing |
| Analysis | All-source assessment | [Assessment](elements/record-analyze.yaml) explaining why entry looks plausible while unloading remains uncertain |
| Dissemination | Product dissemination | [Brief](elements/record-disseminate.yaml) proposing a fallback reservation |
| Evaluation | Learning and evaluation | [Feedback](elements/record-evaluate.yaml) requesting the usable berth's unloading rate |

Compare [value stages](https://endeavoury.github.io/ArchiYAML/intelligence/#value) with [capabilities](https://endeavoury.github.io/ArchiYAML/intelligence/#capabilities). A stage captures the change for the customer. A capability describes a repeatable ability. A process explains how a role exercises that ability. The [strategy view](https://endeavoury.github.io/ArchiYAML/intelligence/#strategy) connects regional expertise and independent review to the decision deadline. [Decision and safeguards](https://endeavoury.github.io/ArchiYAML/intelligence/#purpose) adds the exercise constraints.

## Compare intelligence disciplines

The [Intelligence disciplines view](https://endeavoury.github.io/ArchiYAML/intelligence/#disciplines) shows how [ODNI’s six collection disciplines](https://archive.dni.gov/index.php/what-we-do/what-is-intelligence) support Evidence acquisition. Select a discipline to explore a possible source and its limits. The exercise uses the original source register throughout.

| Discipline | What could it tell us? |
| --- | --- |
| Human intelligence (HUMINT) | Did a supervisor witness the crane test? |
| Open-source intelligence (OSINT) | When did the port announce the channel reopening? |
| Imagery intelligence (IMINT) | Is debris visible beside the berth? |
| Geospatial intelligence (GEOINT) | Does the debris overlap the assigned unloading area? |
| Measurement and signature intelligence (MASINT) | Does the crane’s vibration pattern suggest a fault? |
| Signals intelligence (SIGINT) | Has the harbor beacon resumed transmitting? |

If the imagery report and the berth map use the same photograph, count it once. Neither product establishes how much cargo the crew can unload per hour.

## Compare NATO doctrine

The [NATO doctrine view](https://endeavoury.github.io/ArchiYAML/intelligence/#nato-doctrine) links four Allied Joint Publications (AJPs) to the exercise. These are discussion prompts. The six stages above follow the US model.

The [preface and references of AJP-2.1](https://coi.nato.int/EWCOI/C2%20of%20EW%20Library/CRB%20Development%20Working%20Folder/Doctrine%20Concepts%20%28DOC%29/AJP-2.1%20EDB%20V1%20E.pdf) explain how the intelligence publications fit together.

| Publication | Port Azure discussion prompt |
| --- | --- |
| AJP-2 · Intelligence, counter-intelligence and security | Compare the confidence in channel access with the confidence in unloading capacity. Check which evidence can be shared with the relief desk. |
| AJP-2.1 · Intelligence procedures | Turn the unloading uncertainty into a specific request for the tested berth’s hourly cargo rate before the booking deadline. |
| AJP-2.7 · Joint intelligence, surveillance and reconnaissance | Check whether an existing observation covers the assigned berth after the storm before requesting another report. |
| [AJP-3.26](https://www.gov.uk/government/publications/allied-joint-doctrine-for-the-military-contribution-to-humanitarian-assistance-ajp-326) · Military contribution to humanitarian assistance | Explain how a delay would affect delivery of relief supplies and when the coordinator would need the fallback route. |

## Understand agency roles

[Agency profiles](https://endeavoury.github.io/ArchiYAML/intelligence/#agencies) summarize selected missions from [the Intelligence Community member directory](https://archive.dni.gov/index.php/what-we-do/members-of-the-ic). The [agency capability map](https://endeavoury.github.io/ArchiYAML/intelligence/#agency-capabilities) interprets those missions for discussion.

The directory covers all 18 members. The four portfolios below are teaching groups for this exercise. Each member has a distinct actor, role, capability and potential contribution.

| Domain | Members | Contributions |
| --- | --- | --- |
| [National intelligence](https://endeavoury.github.io/ArchiYAML/intelligence/#national) | Office of the Director of National Intelligence (ODNI), Central Intelligence Agency (CIA), National Security Agency (NSA), National Geospatial-Intelligence Agency (NGA), National Reconnaissance Office (NRO) | [Coordination, foreign developments, signals, geography and space reconnaissance](https://endeavoury.github.io/ArchiYAML/intelligence/#national-reports) |
| [Defense and services](https://endeavoury.github.io/ArchiYAML/intelligence/#military) | Defense Intelligence Agency (DIA), Army Intelligence, Navy Intelligence, Marine Corps Intelligence, Air Force Intelligence, Space Force Intelligence | [Military and service perspectives](https://endeavoury.github.io/ArchiYAML/intelligence/#military-reports) |
| [Homeland and justice](https://endeavoury.github.io/ArchiYAML/intelligence/#security) | Office of Intelligence and Analysis (I&A), United States Coast Guard Intelligence, Federal Bureau of Investigation (FBI), Office of National Security Intelligence (ONSI) | [Homeland, maritime, domestic and trafficking issues](https://endeavoury.github.io/ArchiYAML/intelligence/#security-reports) |
| [Policy and science](https://endeavoury.github.io/ArchiYAML/intelligence/#policy) | Bureau of Intelligence and Research (INR), Office of Intelligence and Counterintelligence (IN), Office of Intelligence and Analysis (OIA) | [Diplomatic, energy and financial issues](https://endeavoury.github.io/ArchiYAML/intelligence/#policy-reports) |

[Community coordination](https://endeavoury.github.io/ArchiYAML/intelligence/#coordination) shows supporting capabilities. It conveys no chain of command. [Relevant perspectives](https://endeavoury.github.io/ArchiYAML/intelligence/#perspectives) considers how geography, foreign developments and diplomacy might affect delivery. The scenario assigns no real agency to the exercise. The reports, system configurations, measures and assignments are fictional.

## Challenge the answer

1. Trace the [handoffs](https://endeavoury.github.io/ArchiYAML/intelligence/#handoffs) across the [first three stages](https://endeavoury.github.io/ArchiYAML/intelligence/#sources) and the [last three stages](https://endeavoury.github.io/ArchiYAML/intelligence/#products).
2. Inspect [evidence provenance](https://endeavoury.github.io/ArchiYAML/intelligence/#lineage). A syndicated article repeating the bulletin adds no independent confirmation.
3. Compare [competing judgments](https://endeavoury.github.io/ArchiYAML/intelligence/#challenge-view). A failed load test would undermine the limited-access assessment. The reviewer keeps the alternative visible.
4. Ask what changes if a berth passes the test but can handle only half the cargo. Update the [terminal report](elements/terminal.yaml) in a local copy. Revise the assessment and brief, then check whether the feedback question has been answered.

## Trace the supporting systems

The [application view](https://endeavoury.github.io/ArchiYAML/intelligence/#services) connects six fictional components to the services used by each process. [Digital records](https://endeavoury.github.io/ArchiYAML/intelligence/#information) identifies the fields needed to connect a published edition to its evidence. The [briefing platform](https://endeavoury.github.io/ArchiYAML/intelligence/#platform) shows where the portal runs. The [roadmap](https://endeavoury.github.io/ArchiYAML/intelligence/#migration) tests whether reviewers can reproduce both the initial brief and its revision.

### Technology at the training center

Open [Data infrastructure](https://endeavoury.github.io/ArchiYAML/intelligence/#infrastructure) to follow each technology service to the application that uses it. These are fictional deployment choices for Port Azure. The linked documentation explains the software features.

| Technology | Exercise application | Stored record |
| --- | --- | --- |
| [Ceph Object Gateway](https://docs.ceph.com/en/reef/radosgw/) | Evidence workspace | An observation file preserves the source family for each claim. |
| [PostgreSQL](https://www.postgresql.org/docs/18/ddl-basics.html) | Analysis workbench | A table keeps each revision of a judgment and its evidence identifiers. |
| [OpenSearch](https://docs.opensearch.org/latest/getting-started/manage-data/) | Briefing portal | An index helps reviewers find the edition sent to a particular audience. |

Select **Assessment database node** and switch to [Stored evidence and brief editions](https://endeavoury.github.io/ArchiYAML/intelligence/#storage). Follow **Judgment revision table** to **Judgment register**, then **Publish reviewed brief**. Which edition would a reviewer need to check if the unloading estimate changed?

### Intelligence software

Open [Intelligence software](https://endeavoury.github.io/ArchiYAML/intelligence/#intelligence-tools) under **System**. The sources document examples of US intelligence use at different times. The Port Azure tasks are fictional and do not imply that these tools run together or remain in service today.

| Tool | Port Azure task | Public source |
| --- | --- | --- |
| i2 Analyst’s Notebook | Connect the bulletin to each article that quotes it so the data steward can spot repeated claims. | [Army Military Intelligence Professional Bulletin, 2016](https://mipb.ikn.army.mil/media/0polxga1/mipb-2016-oct-dec.pdf#page=16) |
| SOCET GXP | Mark visible debris on a dated image and retain its source identifier so reviewers can trace derived maps. | [Army Military Intelligence Professional Bulletin, 2021](https://mipb.ikn.army.mil/media/maaf330m/mipb-2021-01-03-full-issue.pdf#page=23) |
| Esri ArcGIS | Overlay reported debris locations on the berth plan to distinguish an open channel from a usable unloading area. | [NGA IC GIS Portal fact sheet](https://www.nga.mil/assets/files/2024_IC_GIS_Portal_Fact_Sheet.pdf) |
| Tableau | Plot completion times at full and half the assumed unloading rate against the 72-hour deadline. Label both rates as estimates. | [NGA Tearline Yearbook, 2025](https://www.nga.mil/assets/files/2025_Tearline_Yearbook_web.pdf#page=63) |
| Intellipedia | Keep the reviewer’s objection and the missing load test visible alongside the draft judgment for other analysts. | [ODNI fact sheet, 2011](https://archive.dni.gov/files/documents/ODNI%20Fact%20Sheet_2011.pdf#page=3) |

Follow **Evidence quality management** to **Palantir Foundry functions**. Compare the chart of report origins with Foundry’s duplicate groups. How many independent sources support the reopening claim?

### Palantir Foundry in the Port Azure exercise

![Foundry application functions serving business functions and their accountable roles](foundry-functions.svg)

Open **System → Palantir Foundry functions**. Read each column from the top. Foundry performs an application function that serves a business function. The role at the bottom owns the decision.

| Application function | Business function | Human decision |
| --- | --- | --- |
| Group related reports | Evidence quality management | The data steward decides whether a reprinted bulletin counts as independent evidence. |
| Link claims to observations | Assessment management | The lead analyst separates evidence for channel access from evidence for unloading capacity. |
| Flag unsupported judgments | Independent analytic review | The independent reviewer decides whether a missing berth test warrants a challenge. |

Select **Link claims to observations** and follow **Other views → Palantir Foundry evidence links**. The function reads observations and updates evidence identifiers in the judgment register. The review queue reads the register without changing it.

This training configuration draws on [Palantir’s description of pipeline outputs, Ontology links and Workshop applications](https://www.palantir.com/docs/foundry/pipeline-builder/outputs-overview). The exercise invents the rules and responsibilities and makes no claim about agency deployments.

For an agent-assisted review, ask “Which records support the port assessment, which application publishes the brief, and which unresolved question could change the decision? Cite element and relationship IDs.” Connect the [local MCP service](../../docs/mcp.md) to inspect the model programmatically.

## Run this example

Run these commands from the [repository root](../../README.md). Compose mounts only the example folder read-only. Open the [local diagram](http://127.0.0.1:8080).

```sh
ARCHIYAML_MODELS=./example/intelligence docker compose up --build -d --wait
```

## Edit and verify

Edit [intelligence.yaml](intelligence.yaml) and [elements](elements/). Keep stable IDs to preserve shared URLs. With the ArchiYAML CLI and pytest installed, regenerate the exports and run the example tests independently of the library suite.

```sh
demo=example/intelligence
archiyaml validate "$demo/intelligence.yaml" --strict
archiyaml export "$demo/intelligence.yaml" --json > "$demo/exports/intelligence.json"
archiyaml view "$demo/intelligence.yaml" overview --json > "$demo/exports/overview.json"
python -m pytest -q "$demo"
```

## Build the public viewer

With [Node.js 22.22.3+, 24.15.0+ or 26+](../../docs/compatibility.md#runtimes-and-delivery) and the CLI installed, use the same renderer to generate the [preview](intelligence.svg) and [static website](../../docs/viewer.md#github-pages).

```sh
demo="$PWD/example/intelligence"
npm ci --prefix src/frontend
npm run preview --prefix src/frontend -- "$demo/intelligence.yaml" overview "$demo/intelligence.svg"
npm run preview --prefix src/frontend -- "$demo/intelligence.yaml" foundry-functions "$demo/foundry-functions.svg"
npm run pages --prefix src/frontend -- "$demo/intelligence.yaml" https://github.com/Endeavoury/ArchiYAML/tree/master/example/intelligence
ARCHIYAML_TEST_MODEL="$demo/exports/intelligence.json" npm test --prefix src/frontend
```

This command builds a standalone preview. The [release workflow](../../docs/releases.md#publish-the-pages-demos) publishes this example under `/intelligence/` and keeps Google at the site root.
