# Compatibility guide

This page records the source tree's declared requirements and the versions exercised by its workflows. See the [changelog](../CHANGELOG.md) for historical differences.

## Runtimes and delivery

| Component | Baseline | Evidence |
| --- | --- | --- |
| Python library and CLI | Python 3.11 or newer. CI exercises 3.11 and 3.14. | [Package metadata](../pyproject.toml) and [CI](../.github/workflows/test.yml) |
| API container | Python 3.15 on Linux. The workspace reader uses Linux filesystem flags. | [API image](../src/backend/api/Dockerfile) |
| Viewer development | Node.js 22.22.3+, 24.15.0+ or 26+ on the documented lines. CI uses 22. | [Viewer setup](viewer.md#development) |
| Viewer build | Angular 22.3, TypeScript 6.0.x and the committed npm lockfile. The Docker build uses Node 26 and Caddy 2.11. | [Package manifest](../src/frontend/package.json) and [web image](../src/frontend/Dockerfile) |
| Compose | Docker Compose with support for `--wait`. The two-project setup also requires `!override`. | [Override file](../compose.examples.yaml) |
| Release downloads | Linux AMD64 images, wheel, Helm chart, skill ZIPs, VSIX, native Linux x64, Windows x64 and Intel macOS builds for 2.6.4 (use the wheel on Apple silicon), Homebrew formula, WinGet manifest, digests and checksums. CI packages the chart with Helm 3.19.0. | [Release guide](releases.md) |

Use `npm ci` with the lockfile. When upgrading Angular, check the TypeScript peer ranges of both the build package and compiler before changing the [Dependabot settings](../.github/dependabot.yml).

## Model formats

| Identifier | Use | Example |
| --- | --- | --- |
| `archiyaml/v1` | Versioned YAML resources with kind, metadata and spec | [Delivery project](../tests/fixtures/enterprise.yaml) |
| `architecture/v2` | File-based project using element filenames | [Orders project](../tests/fixtures/orders.yaml) |
| `architecture/v1` | Self-contained model with ID references | [Google export](../example/google/exports/google.json) |

The package version, file format and ArchiMate language version are separate. See [modeling guidelines](modeling-guidelines.md) and [ArchiMate coverage](archimate-compliance.md).

The 2.0.0 [namespace change](migration.md#rename-the-cli-and-resource-namespace) breaks compatibility with YAML resources from the original releases through v1.1.0. The [historical rebuilds](releases.md#historical-builds) already use the new namespace.

## 2.x compatibility contract

The [interface snapshot](contracts.json) lists CLI arguments, REST routes and read-only HTTP MCP input schemas. See the [API response guide](api.md), [MCP tools](mcp.md), [resource mapping](resources.md) and [normalized JSON schema](../src/contract/model.schema.json). The CLI returns 0 on success, 1 for failed operations or validation errors and 2 for invalid argument syntax. JSON consumers should ignore unrecognized fields.

Within 2.x, existing documented fields, tool names, CLI options and routes retain their meaning. Command defaults can change. In particular, [2.6.1 changes the scanner output and destination](migration.md#upgrade-the-scanner-from-260-to-261). New optional fields and commands may appear. Deprecations are announced in the changelog with migration instructions before removal in a major release. Verified relationship checks may expand. Review validation changes before upgrading CI. Experimental workspace features, AI provider responses and visual layout coordinates can evolve independently.

Maintainers regenerate the snapshot with `PYTHONPATH=src:src/backend python tools/contracts.py` after reviewing intentional changes. Run `python -m pytest -q tests/test_workspace.py` to check the snapshot and all three input formats.
