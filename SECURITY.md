# ArchiYAML security policy

## Report a vulnerability

[Report a vulnerability privately on GitHub](https://github.com/Endeavoury/ArchiYAML/security/advisories/new). Sign in to submit a report. Keep vulnerability details out of public issues, discussions and pull requests.

Include the affected version or commit, the component and deployment method, the impact, and steps to reproduce the problem. Use a minimal example with synthetic data. Remove credentials, private model data and identifying details from logs and screenshots.

## Choose a release

Use the [latest stable release](https://github.com/Endeavoury/ArchiYAML/releases/latest) and check [published security advisories](https://github.com/Endeavoury/ArchiYAML/security/advisories) for affected versions and fixes. Follow the [release guide](docs/releases.md) to verify downloaded files against `SHA256SUMS`.

## Security status by release

The audit column records npm and Python checks at the original release date. These results do not certify the [historical rebuilds](docs/releases.md#historical-builds). A pass means neither tool reported known vulnerabilities in the dependencies it checked. It does not cover operating system packages in container images or advisories published later.

| Release | Dependency audits | Browser uploads | Recommendation |
| --- | --- | --- | --- |
| [2.7.1](https://github.com/Endeavoury/ArchiYAML/releases/tag/v2.7.1) | [Passed](https://github.com/Endeavoury/ArchiYAML/actions/runs/52502925343) | In memory | Upgrade for model discovery. Check the [provider endpoint](docs/chat.md#api-keys-and-endpoints) before supplying a key. |
| [2.7.0](https://github.com/Endeavoury/ArchiYAML/releases/tag/v2.7.0) | Passed locally (npm and pip-audit) | In memory | Upgrade for the documentation fixes. Review [chat data sharing](docs/chat.md#privacy-and-troubleshooting) before sending a model to a provider. |
| [2.6.5](https://github.com/Endeavoury/ArchiYAML/releases/tag/v2.6.5) | Passed locally (npm and pip-audit) | In memory | Upgrade for direct diagram links and updated viewer assets. |
| [2.6.4](https://github.com/Endeavoury/ArchiYAML/releases/tag/v2.6.4) | [Passed](https://github.com/Endeavoury/ArchiYAML/actions/runs/52321919676) | In memory | Upgrade from 2.6.2 for the dependency updates and new product site. |
| [2.6.3](https://github.com/Endeavoury/ArchiYAML/tree/v2.6.3) (source only) | [Passed](https://github.com/Endeavoury/ArchiYAML/actions/runs/52314632534) | In memory | Update pinned MCP installations to 2.4.1 or later within the 2.x series. |
| [2.6.2](https://github.com/Endeavoury/ArchiYAML/releases/tag/v2.6.2) | [Passed](https://github.com/Endeavoury/ArchiYAML/actions/runs/51881949251) | In memory | Refresh pinned Python dependencies to meet the [updated minimum versions](CHANGELOG.md#262). |
| [2.6.1](https://github.com/Endeavoury/ArchiYAML/releases/tag/v2.6.1) | [Check tag audit](https://github.com/Endeavoury/ArchiYAML/actions/workflows/test.yml?query=branch%3Av2.6.1) | In memory | Review the [release notes](https://github.com/Endeavoury/ArchiYAML/releases/tag/v2.6.1) before deploying. |
| [2.6.0](https://github.com/Endeavoury/ArchiYAML/releases/tag/v2.6.0) | [Check tag audit](https://github.com/Endeavoury/ArchiYAML/actions/workflows/test.yml?query=branch%3Av2.6.0) | In memory | Review the [release notes](https://github.com/Endeavoury/ArchiYAML/releases/tag/v2.6.0) before deploying. |
| [2.5.0](https://github.com/Endeavoury/ArchiYAML/releases/tag/v2.5.0) | [Check tag audit](https://github.com/Endeavoury/ArchiYAML/actions/workflows/test.yml?query=branch%3Av2.5.0) | In memory | Review the [release notes](https://github.com/Endeavoury/ArchiYAML/releases/tag/v2.5.0) before deploying. |
| [2.4.0](https://github.com/Endeavoury/ArchiYAML/releases/tag/v2.4.0) | [Check tag audit](https://github.com/Endeavoury/ArchiYAML/actions/workflows/test.yml?query=branch%3Av2.4.0) | In memory | Review the [release notes](https://github.com/Endeavoury/ArchiYAML/releases/tag/v2.4.0) before deploying. |
| [2.3.0](https://github.com/Endeavoury/ArchiYAML/releases/tag/v2.3.0) | [Check tag audit](https://github.com/Endeavoury/ArchiYAML/actions/workflows/test.yml?query=branch%3Av2.3.0) | In memory | Review the [release notes](https://github.com/Endeavoury/ArchiYAML/releases/tag/v2.3.0) before deploying. |
| [2.2.0](https://github.com/Endeavoury/ArchiYAML/releases/tag/v2.2.0) | [Check tag audit](https://github.com/Endeavoury/ArchiYAML/actions/workflows/test.yml?query=branch%3Av2.2.0) | In memory | Review the [release notes](https://github.com/Endeavoury/ArchiYAML/releases/tag/v2.2.0) before deploying. |
| [2.1.0](https://github.com/Endeavoury/ArchiYAML/releases/tag/v2.1.0) | [Check tag audit](https://github.com/Endeavoury/ArchiYAML/actions/workflows/test.yml?query=branch%3Av2.1.0) | In memory | Review the [release notes](https://github.com/Endeavoury/ArchiYAML/releases/tag/v2.1.0) before deploying. |
| [2.0.0](https://github.com/Endeavoury/ArchiYAML/releases/tag/v2.0.0) | [Passed](https://github.com/Endeavoury/ArchiYAML/actions/runs/51450694731) | In memory | Review renamed environment variables and validate a copy of each [migrated project](docs/migration.md#rename-the-cli-and-resource-namespace). |
| [1.1.0](https://github.com/Endeavoury/ArchiYAML/releases/tag/archiyaml-v1.1.0) | [Passed](https://github.com/Endeavoury/ArchiYAML/actions/runs/51327013150) | In memory | Keep local CLI history and snapshot storage private. |
| [1.0.1](https://github.com/Endeavoury/ArchiYAML/releases/tag/archiyaml-v1.0.1) | [Check tag audit](https://github.com/Endeavoury/ArchiYAML/actions/workflows/test.yml?query=branch%3Av1.0.1) | In memory | Choose SVG, PNG or PDF from a single Export button in the viewer. |
| [1.0.0](https://github.com/Endeavoury/ArchiYAML/releases/tag/archiyaml-v1.0.0) | [Check tag audit](https://github.com/Endeavoury/ArchiYAML/actions/workflows/test.yml?query=branch%3Av1.0.0) | In memory | Stabilize CLI, REST and MCP contracts and improve workspace, policy and exchange checks. |
| [1.0.0-rc.1](https://github.com/Endeavoury/ArchiYAML/releases/tag/archiyaml-v1.0.0-rc.1) | [Passed](https://github.com/Endeavoury/ArchiYAML/actions/runs/51149557958) | In memory | Preview SQLite collaboration, local MCP editing, AI chat and AWS inventory reconciliation. |
| [0.9.0](https://github.com/Endeavoury/ArchiYAML/releases/tag/archiyaml-v0.9.0) | [Passed](https://github.com/Endeavoury/ArchiYAML/actions/runs/51148261463) | In memory | Add policy checks, quality reports, diagram downloads and ArchiMate XML exchange. |
| [0.8.0](https://github.com/Endeavoury/ArchiYAML/releases/tag/archiyaml-v0.8.0) | [Passed](https://github.com/Endeavoury/ArchiYAML/actions/runs/51147521984) | In memory | Compare models by stable ID and link architectural decisions to records. |
| [0.7.0](https://github.com/Endeavoury/ArchiYAML/releases/tag/archiyaml-v0.7.0) | [Passed](https://github.com/Endeavoury/ArchiYAML/actions/runs/51147132990) | In memory | Trace bounded dependency paths across layers with the CLI, API, viewer and five new MCP tools. |
| [0.6.0](https://github.com/Endeavoury/ArchiYAML/releases/tag/archiyaml-v0.6.0) | [Passed](https://github.com/Endeavoury/ArchiYAML/actions/runs/51146743337) | In memory | Add project starters, structured diagnostics and verified relationship checks. |
| [0.5.0](https://github.com/Endeavoury/ArchiYAML/releases/tag/archiyaml-v0.5.0) | [Passed](https://github.com/Endeavoury/ArchiYAML/actions/runs/50941481485/job/157258389163) | In memory | Use this release for the updated Python dependencies and container images. |
| [0.4.1](https://github.com/Endeavoury/ArchiYAML/releases/tag/archiyaml-v0.4.1) | [Passed](https://github.com/Endeavoury/ArchiYAML/actions/runs/50937424817/job/157244737532) | In memory | Upgrade for the dependency updates in 0.5.0. |
| [0.4.0](https://github.com/Endeavoury/ArchiYAML/releases/tag/archiyaml-v0.4.0) | No release audit recorded | Temporary files | Upgrade before accepting uploads. |
| [0.2.1](https://github.com/Endeavoury/ArchiYAML/releases/tag/archiyaml-v0.2.1) | No release audit recorded | Temporary files | Upgrade before accepting uploads. |
| [0.2.0](https://github.com/Endeavoury/ArchiYAML/releases/tag/archiyaml-v0.2.0) | No release audit recorded | Temporary files | Upgrade before accepting uploads. |
| [0.1.0](https://github.com/Endeavoury/ArchiYAML/releases/tag/archiyaml-v0.1.0) | No release audit recorded | Temporary files | Upgrade before accepting uploads. |

Starting with 0.4.1, the API resolves uploaded filenames in memory. Earlier releases used uploader-supplied names to create directories and write files in a temporary directory.

## Protect architecture data

- **API and MCP** — Read access is unauthenticated. Optional layout writes require a bearer token. Keep both on a trusted network and mount only the projects you intend to share, read-only. Anyone who can reach the services can read mounted models and their properties. See the [MCP guide](docs/mcp.md).
- **Browser uploads** — The API limits each upload request to 8 MiB and 1,000 YAML files. It resolves references only within that request. Uploaded projects are unavailable through MCP.
- **Static sites** — Review the full exported model before publishing. Visitors can download the JSON, including properties that a diagram may omit. See the [static viewer guide](docs/viewer.md#github-pages).

## GitHub security checks

| Check | Coverage | When it runs |
| --- | --- | --- |
| CodeQL | Python, JavaScript, TypeScript and GitHub Actions workflows | GitHub default code scanning |
| [Dependency Review](.github/workflows/test.yml) | Fails the check for newly introduced vulnerabilities rated low or higher | Pull requests |
| [Dependency audit](.github/workflows/security.yml) | Checks the npm lockfile including development dependencies, and the Python 3.12 environment including API and test dependencies | Daily, on demand and during CI |
| [Dependabot](.github/dependabot.yml) | Proposes updates for Python and npm packages, Docker base images and GitHub Actions | Daily for Python and npm, weekly for Docker and Actions |

The [release workflow](.github/workflows/test.yml) blocks publication if the dependency audit fails. A passing audit covers known advisories for the package versions checked at that time. Other platforms and later installations may resolve different dependency versions. Review update proposals for compatibility and rerun the checks before merging.
