# Compatibility guide

This page records the source tree's declared requirements and the versions exercised by its workflows. See the [changelog](../CHANGELOG.md) for historical differences.

## Runtimes and delivery

| Component | Baseline | Evidence |
| --- | --- | --- |
| Python library and CLI | Python 3.11 or newer. CI exercises 3.11 and 3.14. | [Package metadata](../pyproject.toml) and [CI](../.github/workflows/test.yml) |
| API container | Python 3.12 on Linux. The workspace reader uses Linux filesystem flags. | [API image](../src/backend/api/Dockerfile) |
| Viewer development | Node.js 22.22.3+, 24.15.0+ or 26+ on the documented lines. CI uses 22. | [Viewer setup](viewer.md#development) |
| Viewer build | Angular 22.3, TypeScript 6.0.x and the committed npm lockfile. The Docker build uses Node 26 and Caddy 2.11. | [Package manifest](../src/frontend/package.json) and [web image](../src/frontend/Dockerfile) |
| Compose | Docker Compose with support for `--wait`. The two-project setup also requires `!override`. | [Override file](../compose.examples.yaml) |
| Release downloads | Linux AMD64 image archives, Python wheel, Helm chart and client skill ZIPs. CI packages the chart with Helm 3.19.0. | [Release guide](releases.md) |

Use `npm ci` with the lockfile. When upgrading Angular, check the TypeScript peer ranges of both the build package and compiler before changing the [Dependabot settings](../.github/dependabot.yml).

## Model formats

| Identifier | Use | Example |
| --- | --- | --- |
| `archiyaml/v1` | Versioned YAML resources with kind, metadata and spec | [Delivery project](../tests/fixtures/enterprise.yaml) |
| `architecture/v2` | File-based project using element filenames | [Orders project](../tests/fixtures/orders.yaml) |
| `architecture/v1` | Self-contained model with ID references | [Google export](../example/google/exports/google.json) |

The package version, file format and ArchiMate language version are separate. See [modeling guidelines](modeling-guidelines.md) and [ArchiMate coverage](archimate-compliance.md).
