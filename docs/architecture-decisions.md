# Architecture decision records

These records describe choices visible in the implementation. They are retrospective summaries. Use the [architecture overview](../ARCHITECTURE.md) for the runtime diagrams.

## ADR 001 — Share elements across views

**Implemented.** A service can appear in both a business process diagram and a deployment diagram. Duplicating the service would make renames and relationship changes difficult to reconcile.

Keep identity and ownership in one element file. Store layout and visibility in each view. A title can change independently of the ID. Changing an ID requires updating filenames, references and saved links. See the [resource format](resources.md).

## ADR 002 — Separate rule coverage from validity

**Implemented.** The available relationship evidence covers a subset of possible combinations. The [validator](../src/backend/archiyaml/validation.py) warns about unchecked triples in ordinary mode and rejects them in strict mode. Explicitly denied triples fail in both modes.

This lets teams explore a new combination while keeping published examples within the [verified subset](sources.md#relationship-evidence). A new allow rule needs evidence and regression tests.

## ADR 003 — Isolate uploads from the workspace

**Implemented in 0.4.1.** Browser users need to inspect local projects without publishing them to other readers. The [upload reader](../src/backend/api/workspace.py) resolves names against the request's file map in memory. Mounted projects continue to use a separate filesystem reader.

This removes uploader-controlled filesystem writes. The trade-off is that an uploaded project must fit in one request and be reopened after changes.

## ADR 004 — Publish static snapshots

**Implemented.** The [Pages build](../src/frontend/pages.js) bundles the viewer with model JSON. Readers can navigate without a running API. The build compares both examples with their checked-in exports. A published snapshot exposes the full exported data and stays unchanged until rebuilt.

## Proposing a decision

Add a numbered section with a short title, status, problem, alternatives, decision, consequences and a verification link. If a later decision replaces one, link the two records and preserve the original rationale.
