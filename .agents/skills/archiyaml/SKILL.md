---
name: archiyaml
description: Create or update ArchiYAML architecture projects from natural-language prompts, system descriptions or design notes. Use for ArchiMate elements, relationships and diagram views stored as YAML.
---

# Author ArchiYAML

Write the requested files in the workspace. Run commands from the workspace root with the ArchiYAML CLI installed in the active Python environment. Use the matching release wheel or follow the source checkout quick start.

## Interpret the request

- Identify the model, audience, concepts, interactions and requested views. Inspect the target files first. If configured, use ArchiYAML MCP search and neighbor tools for read-only context. Check IDs against local files before editing.
- Use `archiyaml describe ApplicationService` or another candidate kind to check meaning and direction. Distinguish software components from the services they expose. For “fulfillment uses tracking”, the tracking service **serves** the fulfillment process. Use Flow for transfers and Triggering for causal sequence.
- Reuse stable IDs across views. Choose globally unique lowercase slugs for new records. Include supplied descriptions, owners and properties. Omit unknown operational facts and template sample values. Report modeling assumptions.
- Show both endpoints of every visible edge. Keep styling and layout in views. Default to an overview with automatic layout when no viewpoint is specified.

For layered views, use `metadata.labels.architecture` on each view. Use `enterprise` for goals and value streams, `domain` for capabilities, roles and processes, `solution` for services and information flows, and `system` for runtime and deployment. Reuse IDs across levels so readers can follow a shared element through the viewer.

## Create a project

Use a fresh directory, defaulting to `models/<model-id>`. Translate the prompt into an architecture/v1 model matching `model.schema.json` (in the checkout root or alongside this skill). Pass it to the helper through stdin. Use a quoted heredoc or a temporary file. Keep prompt content out of shell commands.

For “Show how order tracking supports fulfillment”, adapt this example.

```sh
python .agents/skills/archiyaml/scripts/create.py models/orders <<'MODEL'
format: architecture/v1
archimate: '3.2'
model: {id: orders, name: Order fulfillment}
elements:
  - {id: fulfill, group: business, type: BusinessProcess, name: Fulfill order}
  - {id: tracking, group: application, type: ApplicationService, name: Order tracking}
relationships:
  - {id: supports, type: Serving, source: tracking, target: fulfill}
views:
  - id: overview
    name: Business support
    direction: TB
    nodes: [{ref: fulfill}, {ref: tracking}]
    edges: [{ref: supports}]
MODEL
```

The helper writes `architecture.yaml` and `elements/<id>.yaml` as archiyaml/v1 resources. It validates and resolves views before publishing. Pass `--strict` if verified rules are required.

## Update an existing project

Edit the relevant files directly, preserving the existing format, comments and unrelated changes. Use `archiyaml template <Kind>` to inspect rich resource fields. Keep `metadata.name` and filenames stable on display renames. Add relationships to `spec.relationships` using endpoint IDs. Views reference element filenames and edge IDs. For a second view, reuse files and give the view its own ID.

## Verify the result

Run `archiyaml validate <manifest>` and `archiyaml view <manifest> <view-id> --json` for each affected view. Check selected concepts and edge directions against the prompt. Fix errors. Report unchecked combinations separately. Never change meaning to silence a warning. Return the manifest path, view IDs, assumptions and validation outcome. The viewer can open the project folder directly.
