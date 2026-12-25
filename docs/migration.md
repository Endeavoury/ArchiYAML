# Upgrade an ArchiYAML deployment

Choose a target from the [changelog](../CHANGELOG.md). Check its [security status](../SECURITY.md#security-status-by-release), license and [runtime requirements](compatibility.md) before changing an installation.

## Upgrade the scanner from 2.6.0 to 2.6.1

In 2.6.0, `archiyaml scan` generated a dependency inventory in `./architecture/` relative to the working directory. In 2.6.1 the default is an [Application Structure view](scanner.md) in the source directory. The scanner creates `architecture.yaml` and `elements/` there and stops if either already exists.

To keep the previous behavior in a script, use `archiyaml scan . --packages -o architecture` from the project root with a fresh destination. For just local dependencies use `--local-only -o architecture`. To try the new view alongside an existing model, run `archiyaml scan . -o structure-review`, then `archiyaml validate structure-review/architecture.yaml --strict`. Review the generated files before merging hand edits. Existing YAML needs no conversion.

## Before changing versions

Record the current image tags or digests, Helm values, CLI version and project revision. Keep a separate copy of the complete project directory, including element files. Record the IDs of a representative view and a relationship readers use.

For a reproducible rehearsal, use this bundled project with the old CLI, then run the same commands with the new CLI in a separate environment.

```sh
archiyaml validate tests/fixtures/orders.yaml --strict
archiyaml view tests/fixtures/orders.yaml overview --json
archiyaml export tests/fixtures/orders.yaml
```

Compare model IDs, relationship endpoints, view membership and warnings. Repeat with a copy of your own project and its view ID. Keep the original YAML under version control.

## Rename the CLI and resource namespace

The CLI and resource namespace rename is the breaking change in 2.0.0. If you used the original pre-2.0 packages, work on a copy of your project. The [historical rebuilds](releases.md#historical-builds) already use the new namespace. Install the [2.0.0 wheel](releases.md) in a fresh virtual environment. Update scripts and Python imports to use `archiyaml` and environment variables to use the `ARCHIYAML_` prefix.

1. Set `apiVersion: archiyaml/v1` on the manifest and each versioned resource in the elements directory. Leave `architecture/v1` and `architecture/v2` identifiers unchanged.
2. Update annotation keys to `archiyaml.io/kind-ref` and URI prefixes to `archiyaml://`. Preserve the catalog path and kind. Rename the decision property to `archiyaml.decisions` where present.
3. Run `archiyaml validate architecture.yaml --strict` and compare the export with the original. Regenerate derived files and update any schema references.
4. Use the `archiyaml-api` and `archiyaml-web` images and the `archiyaml` Helm chart. Reinstall the `archiyaml` and `archiyaml-context` skills if you use them. Keep prior edit history separate because undo and snapshots may restore files with the previous namespace.

## Changes to check

| Upgrade | What to check |
| --- | --- |
| 0.2.0 to 0.2.1 | Update scripts that refer to the former source layout. See the [directory map](CONTRIBUTING.md#repository-layout). |
| Through 0.4.0 | Set the intended model directory explicitly if a deployment relied on the previous default example. Review the license bundled with the target version. |
| Through 0.4.1 | Exercise browser uploads separately from mounted projects. Check the in-memory file and request limits. |
| 0.4.1 to 0.5.0 | Reinstall Python dependencies or use the matching release images. Run `npm ci --prefix src/frontend` for frontend development. No YAML rewrite is required for this dependency update. |

## Upgrade from 0.5.0 through 1.0.0

Existing YAML projects need no bulk conversion. Run strict validation before and after the upgrade. The relationship table expanded from 67 to 260 verified combinations in 0.6.0. Previously unchecked links can become verified denials or allowances. The optional key `model.properties.archiyaml.decisions` is now reserved for [linked decisions](decision-template.md). Review existing uses of that key.

Install the matching CLI and client skill archives together. The authoring helper uses the CLI package's project writer. Clients that restrict MCP tools by name can opt into [analysis](mcp.md#cross-layer-analysis), `compare_models` and `get_quality_report`. No changes to the HTTP endpoint are needed.

For SQLite users, export to a fresh folder and commit the reviewed YAML before switching versions. Retain the database separately. Older releases can consume the YAML format but cannot open the workspace database. To revert an edit within 1.0 use [revision history](workspace.md#review-and-undo).

## Verify and roll back

Install the [matching packages](releases.md), keeping the API and viewer on the same release. Compare the project listing, open the selected view and follow the relationship in both directions. Check MCP access separately if enabled.

If a regression blocks deployment, restore the previous image references and configuration, then restore the saved project revision if it changed. Review security implications before re-enabling an older service. Report a sanitized [reproduction](../SUPPORT.md).
