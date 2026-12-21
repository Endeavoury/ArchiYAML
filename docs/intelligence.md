# The Port Azure intelligence exercise

[Open the interactive model](https://endeavoury.github.io/ArchiYAML/) or inspect the [YAML project](../examples/intelligence.yaml). Select any element to read its description, properties and relationships. Each view shares the same underlying records.

A storm has damaged a fictional overseas port. A relief coordinator has until 16:00 UTC to reserve transport. **Can a ship enter and unload within 72 hours?** Entering the channel and unloading cargo require different evidence. The exercise follows what happens when the first reports answer only half of the question.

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

[Agency profiles](https://endeavoury.github.io/ArchiYAML/#agencies) summarize selected missions from [ODNI's member directory](https://www.dni.gov/index.php/what-we-do/members-of-the-ic). The [agency capability map](https://endeavoury.github.io/ArchiYAML/#agency-capabilities) interprets those missions for discussion.

| Organization | Perspective illustrated |
| --- | --- |
| ODNI | Coordination across intelligence organizations |
| FBI | Domestic national security threats |
| NSA | Foreign signals intelligence |
| CIA | Foreign intelligence and analysis |
| NGA | Geographic and imagery analysis |
| DIA | Military and defense developments |
| State / INR | Implications for foreign policy |

[Community coordination](https://endeavoury.github.io/ArchiYAML/#coordination) shows supporting capabilities. It conveys no chain of command. [Relevant perspectives](https://endeavoury.github.io/ArchiYAML/#perspectives) considers how geography, foreign developments and diplomacy might affect delivery. The scenario assigns no real agency to the exercise. All reports, systems, measures and assignments are fictional.

## Challenge the answer

1. Trace the [handoffs](https://endeavoury.github.io/ArchiYAML/#handoffs) across the [first three stages](https://endeavoury.github.io/ArchiYAML/#sources) and the [last three stages](https://endeavoury.github.io/ArchiYAML/#products).
2. Inspect [evidence provenance](https://endeavoury.github.io/ArchiYAML/#lineage). A syndicated article repeating the bulletin adds no independent confirmation.
3. Compare [competing judgments](https://endeavoury.github.io/ArchiYAML/#challenge-view). A failed load test would undermine the limited-access assessment. The reviewer keeps the alternative visible.
4. Ask what changes if a berth passes the test but can handle only half the cargo. Update the [terminal report](../examples/elements/terminal.yaml) in a local copy. Revise the assessment and brief, then check whether the feedback question has been answered.

## Trace the supporting systems

The [application view](https://endeavoury.github.io/ArchiYAML/#services) connects six fictional components to the services used by each process. [Digital records](https://endeavoury.github.io/ArchiYAML/#information) identifies the fields needed to connect a published edition to its evidence. The [briefing platform](https://endeavoury.github.io/ArchiYAML/#platform) shows where the portal runs. The [roadmap](https://endeavoury.github.io/ArchiYAML/#migration) tests whether reviewers can reproduce both the initial brief and its revision.

For an agent-assisted review, ask “Which records support the port assessment, which application publishes the brief, and which unresolved question could change the decision? Cite element and relationship IDs.” Connect the [local MCP service](mcp.md) to inspect the model programmatically.
