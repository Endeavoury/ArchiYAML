# Upgrade an ArchiYAML deployment

Choose a target from the [changelog](../CHANGELOG.md). Check its [security status](../SECURITY.md#security-status-by-release), license and [runtime requirements](compatibility.md) before changing an installation.

## Before changing versions

Record the current image tags or digests, Helm values, CLI version and project revision. Keep a separate copy of the complete project directory, including element files. Record the IDs of a representative view and a relationship readers use.

For a reproducible rehearsal, use this bundled project with the old CLI, then run the same commands with the new CLI in a separate environment.

```sh
archiyaml validate tests/fixtures/orders.yaml --strict
archiyaml view tests/fixtures/orders.yaml overview --json
archiyaml export tests/fixtures/orders.yaml
```

Compare model IDs, relationship endpoints, view membership and warnings. Repeat with a copy of your own project and its view ID. Keep the original YAML under version control.

## Changes to check

| Upgrade | What to check |
| --- | --- |
| 0.2.0 to 0.2.1 | Update scripts that refer to the former source layout. See the [directory map](CONTRIBUTING.md#repository-layout). |
| Through 0.4.0 | Set the intended model directory explicitly if a deployment relied on the previous default example. Review the license bundled with the target version. |
| Through 0.4.1 | Exercise browser uploads separately from mounted projects. Check the in-memory file and request limits. |
| 0.4.1 to 0.5.0 | Reinstall Python dependencies or use the matching release images. Run `npm ci --prefix src/frontend` for frontend development. No YAML rewrite is required for this dependency update. |

## Verify and roll back

Install the [matching packages](releases.md), keeping the API and viewer on the same release. Compare the project listing, open the selected view and follow the relationship in both directions. Check MCP access separately if enabled.

If a regression blocks deployment, restore the previous image references and configuration, then restore the saved project revision if it changed. Review security implications before re-enabling an older service. Report a sanitized [reproduction](../SUPPORT.md).
