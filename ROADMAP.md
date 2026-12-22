# ArchiYAML roadmap to 1.0.0

The goal for 1.0.0 is to let a team author a model in YAML, trace a business dependency, review a proposed change in Git and share the result with colleagues and AI assistants.

All 18 features below are required for 1.0.0, including decision records and ArchiMate exchange. Versions are targets without assigned dates. An unchecked box means the acceptance criteria are still open. See the [changelog](CHANGELOG.md) for shipped functionality.

| Target | What users can do | Required features |
| --- | --- | --- |
| 0.6.0 | Start a project and correct modeling errors | Project scaffolding, relationship validation, actionable diagnostics |
| 0.7.0 | Investigate dependencies across views | Impact analysis, multi-hop MCP queries |
| 0.8.0 | Review architecture changes and their rationale | Semantic diff, linked decision records |
| 0.9.0 | Enforce team standards and share models | Policy as code, quality dashboard, diagram export, ArchiMate exchange |
| 1.0.0-rc.1 | Rehearse an upgrade with existing projects and integrations | Stable schema and API contracts |
| 1.0.0 | Install the verified release | Six additional requirements below and all release checks |

## 0.6.0 — Create and validate a project

- [x] **Project scaffolding.** Extend the existing CLI templates with complete starter projects for a single service and a four-level architecture. Generate a manifest, reusable element files and views. Both starters must pass strict validation, open in the viewer and refuse to overwrite existing work. Include equivalent Claude Code and Codex prompts.
- [x] **Extended ArchiMate validation.** Collect unchecked combinations from real models, publish the selected cases and expand the [evidence-backed rules](docs/sources.md). Exercise permitted, denied and unchecked cases in ordinary and strict modes. Publish the coverage change and keep the distinction between an unknown rule and an invalid relationship visible.
- [x] **Actionable diagnostics.** Give CLI, API and viewer users the same diagnostic code, severity, source filename, location, affected ID and suggested correction. A missing node in a view must be identifiable and fixable from the viewer without consulting server logs. Include machine-readable output for CI.

## 0.7.0 — Trace dependencies across layers

- [x] **Impact analysis.** Share one traversal implementation across the CLI, REST API, viewer and MCP. Support upstream and downstream queries, depth limits and relationship filters. Show the path, relationship direction and relevant views for each result. Handle cycles, disconnected elements and truncated results. Support keyboard navigation from search to an element, its neighbors and another view.
- [x] **Multi-hop MCP queries.** Add read-only `analyze_impact`, `find_path`, `trace_layers`, `find_orphans` and `get_architecture_summary`. Return stable IDs and project citations. Test bounded results against a running server from the [Claude Code and Codex demo](docs/demo/README.md). Add `compare_models` in 0.8.0 and `get_quality_report` in 0.9.0 as their underlying features ship.

Use the order-tracking demo as a regression case. Starting at `runtime`, the result must explain the path to `reliable` through `tracking`, `fulfill` and `delivery`. Distinguish the Serving dependency from the Realization links. An architecture path alone cannot confirm an outage.

## 0.8.0 — Review changes in Git

- [ ] **Semantic diff.** Compare two projects or exports by stable ID. Report additions, removals, renames, property edits, changed endpoints and view changes separately. Ignore YAML key ordering and distinguish layout edits from dependency changes. Provide CLI text and JSON, a GitHub Actions example that summarizes a pull request and the read-only MCP tool `compare_models` for mounted snapshots.
- [ ] **Linked architecture decision records.** Provide a Markdown template with decision ID, status, context, decision and consequences. Link decisions to element and relationship IDs, expose the links in the viewer and MCP context, and report broken references. A display rename must preserve the link.

Review two changes to the demo. Renaming Order tracking to Parcel tracking must preserve identity. Removing `supports` and its view reference must produce a dependency removal and a view change. The pull request summary must make the difference clear.

## 0.9.0 — Govern and share models

- [ ] **Policy as code.** Define versioned YAML policies for required fields by kind, with rule IDs and warning or error severity. Support a CLI policy file and CI exit codes. A missing owner can fail a team policy while the same model still passes structural validation. Report malformed policies separately.
- [ ] **Quality dashboard.** Show element, relationship and view counts, owner and description coverage, isolated elements, unchecked relationships and policy violations. Define the denominator for each percentage. Link findings to affected records and return matching results through `get_quality_report`.
- [ ] **Diagram export.** Extend [existing SVG export](docs/viewer.md) with PNG and PDF. Verify that all three formats include off-screen content, readable labels, relationship markers and explicit positions on the same reference view.
- [ ] **ArchiMate exchange.** Import and export The Open Group ArchiMate Model Exchange File Format. Publish a mapping of supported concepts, properties, relationships and views. Validate exported XML against the target schema and round-trip an independently produced fixture. Preserve identity and endpoints, report unsupported data and prevent silent loss.

Start exchange mapping and fixture selection in 0.6.0. Start prototyping export against a large diagram in 0.7.0. Resolve format changes before the release candidate.

## 1.0.0-rc.1 — Freeze public contracts

- [ ] **Stable schema and API contracts.** Publish the supported YAML schemas, normalized JSON, CLI options and exit codes, REST responses and MCP tool schemas. Define compatibility, deprecation and migration rules for 1.x. Run contract tests against all three [existing model formats](docs/compatibility.md), including projects created with 0.5.0. Document intentional changes and rollback steps in the [migration guide](docs/migration.md).

Run the full workflow from a clean installation. Generate YAML in each assistant, validate it, inspect the same dependency through MCP and the viewer, compare a change, apply a policy and export the result. Record the tested versions and any limitations.

## 1.0.0 — Release checks

- [ ] Link each completed feature above to its tests, documentation and release notes. Resolve any open acceptance failures before tagging.
- [ ] Run [backend, viewer and example tests](docs/testing.md), [release verification](docs/verification.md) and dependency audits. Verify the wheel, container images, Helm chart and both client skill archives from the release candidate.
- [ ] Record model size, validation time, traversal time and viewer load time for both bundled examples. Investigate regressions against the candidate baseline.
- [ ] Rehearse upgrade and rollback with a multi-file project. Verify that stable IDs, saved view links and MCP queries survive the upgrade.
- [ ] Publish the [release notes and installation instructions](docs/releases.md), compatibility guarantees, known limitations and updated public demos.

## Additional 1.0.0 requirements

These six features must be available before the final release. Keep collaboration, database storage, writes and external connections opt-in.

| Feature | Acceptance criterion |
| --- | --- |
| Graphical diagram editing | Save a layout change while preserving IDs and unrelated YAML |
| Real-time collaboration | Reconcile concurrent edits without silently losing changes |
| Database-backed storage | Round-trip a project between a database and its Git-managed files |
| Native AI chat in the viewer | Answer a question with links to the supporting model records |
| Writable MCP operations | Preview, authorize and audit a reversible change with explicit write access |
| Cloud infrastructure discovery | Preview discovered resources and reconcile them with existing IDs |

## Propose a change

Open a [feature request](https://github.com/Endeavoury/ArchiYAML/issues/new?template=feature_request.md) with the user's question, an example and a measurable outcome. For format changes, include an [architecture decision record](docs/architecture-decisions.md).
