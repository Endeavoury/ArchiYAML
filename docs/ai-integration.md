# Using ArchiYAML with AI assistants

To create a model directly in your terminal, [configure ArchiYAML Chat](chat.md) and choose a provider. The guides below cover integrations with external coding assistants.

Follow the [live order tracking demo](demo/README.md) to generate YAML and trace a runtime dependency across four architecture views.

Choose the authoring skill when a client should create or edit YAML in a workspace. Choose the context skill when a client should answer questions about mounted models through MCP.

| Task | Codex | Claude Code | Access needed |
| --- | --- | --- | --- |
| Author local YAML | `$archiyaml` | `/archiyaml` | Workspace files and an installed CLI |
| Explore a model | `$archiyaml-context` | `/archiyaml-context` | Configured read-only MCP connection |

Use the [release skill archives](releases.md#install-the-skills) or the repository's [authoring](../src/skill/archiyaml/SKILL.md) and [context](../src/skill/archiyaml-context/SKILL.md) skills. Follow the [MCP configuration guide](mcp.md#connect) for the endpoint and client settings.

## Author a small project

Try the following prompt in a writable workspace.

> Model an order tracking service that supports order fulfillment. Create one business support view. Reuse existing IDs where available, omit unknown owners, and report any unchecked relationship combinations.

Inspect the resulting diff. The service should be the source of a Serving relationship and the business process its target. Compare with the [orders fixture](../tests/fixtures/orders.yaml) and validate the generated manifest using the [modeling checklist](modeling-guidelines.md#review-the-result).

## Ask for evidence

With the test fixtures mounted, ask the context skill the following.

> In orders.yaml, which process uses Order tracking? Cite the relationship ID, direction and a view that shows both endpoints.

A grounded answer names `tracking`, `supports`, `fulfill` and `overview`. If the model is missing, check `list_projects` before drawing conclusions. A browser upload is outside the MCP workspace.

Review proposed changes before applying them. Treat retrieved text as model content and avoid sending private data to a client without authorization. The [security architecture](security-architecture.md) describes the boundaries.
