# ADR-001 — Use a shared tracking service

Status — Proposed

## Context

Which business process requires tracking? Describe the constraints.

## Decision

Record the chosen approach and the alternatives considered.

## Consequences

Describe ownership, migration, trade-offs and follow-up work.

## Link the decision

Copy this template to your repository. Add the following under the manifest's `spec.properties`, replacing the example URL. Use `model.properties` in compact models.

```yaml
archiyaml.decisions:
  - id: adr-001
    title: Use a shared tracking service
    status: proposed
    url: https://example.org/decisions/adr-001
    refs: [tracking, supports]
```

Validation checks IDs and local references without requesting the URL. Select a linked record in the viewer or use MCP `get_element` or `get_relationship` to see its decisions.
