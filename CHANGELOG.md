# ArchiYAML changelog

Historical downloads through 1.1.0 are [reissued builds](docs/releases.md#historical-builds) with the unified `archiyaml` name. The entries below describe the original releases. See [security status by release](SECURITY.md#security-status-by-release) for audit results and the [migration guide](docs/migration.md) before upgrading.

## Unreleased

## [2.7.1](https://github.com/Endeavoury/ArchiYAML/releases/tag/v2.7.1)

- [Chat setup](docs/chat.md) now lists models using the provider key. Filter by name, select by number or use `/model` to switch during a session.

## [2.7.0](https://github.com/Endeavoury/ArchiYAML/releases/tag/v2.7.0)

- [ArchiYAML Chat](docs/chat.md) drafts and validates models from the terminal with OpenAI, Claude, Gemini or a compatible server. Review changes, undo a revision and save a new YAML project.
- The documentation generator handles standalone template comments during Markdown parsing and builds summaries from heading text. This addresses two CodeQL findings and preserves example code.
- The standalone macOS build and Homebrew formula target Intel. Use the Python wheel on Apple silicon.

## [2.6.5](https://github.com/Endeavoury/ArchiYAML/releases/tag/v2.6.5)

- Share a dedicated URL for each of the 154 [demo diagrams](https://archiyaml.com/demos/). Old bookmarks still resolve to the selected view.
- Browse the [documentation](docs/README.md) by task, layer or type. The site includes a searchable sidebar, a seven-layer walkthrough, a sitemap and page-specific search previews.
- Update the Inter font package to 6.0.0. The macOS executable and Homebrew formula target Intel. Use the Python wheel on Apple silicon.

## [2.6.4](https://github.com/Endeavoury/ArchiYAML/releases/tag/v2.6.4)

- The [product homepage](https://archiyaml.com/) explains the features and shows how a YAML relationship maps to a diagram across four architecture levels.
- Open [Google](https://archiyaml.com/google/) or [US Intelligence](https://archiyaml.com/intelligence/) from the homepage. Old Google diagram links still work. Select the ArchiYAML logo in either example to return home.
- This release includes the dependency updates below. The standalone Mac download and Homebrew formula target Intel for 2.6.4. On Apple silicon, [install the wheel](docs/installation.md#desktop-downloads).

## [2.6.3](https://github.com/Endeavoury/ArchiYAML/tree/v2.6.3) (source tag only)

The macOS runner was unavailable during publication. Use 2.6.4 for downloads.

- The API container now uses `python:3.15-slim`. The MCP dependency requires version 2.4.1 or later within the 2.x series (#22, #25).
- The viewer now uses Angular CDK 22.3.5 and Lucide 1.96.0 (#24, #26, #27).
- The VS Code extension now uses vscode-languageclient 12.0.0 (#23).

## [2.6.2](https://github.com/Endeavoury/ArchiYAML/releases/tag/v2.6.2)

- Use the [accessibility guide](ACCESSIBILITY.md) to navigate the viewer with a keyboard, read connections as text and report barriers.
- Raise the minimum versions of ruamel.yaml, argcomplete, Rich and rich-argparse. Daily dependency audits now cover the VS Code extension tools.
- Pin GitHub Actions to commits, limit checkout credentials and retry failed native uploads. Routine macOS checks use Intel runners. Release builds still target Apple Silicon.

## [2.6.1](https://github.com/Endeavoury/ArchiYAML/releases/tag/v2.6.1)

Generate a compact Application Structure viewpoint with `archiyaml scan`. The scanner writes `architecture.yaml` and `elements/` directly in the scanned project root by default. Inspect API resources, UI consumers, worker functions and data objects. Use `--packages` for the previous dependency inventory.

## [2.6.0](https://github.com/Endeavoury/ArchiYAML/releases/tag/v2.6.0)

Scan .NET, Java, Python, Go, Node.js, React and Angular projects with `archiyaml scan`. Generate editable application, technology and combined views with local and external dependency relationships.

## [2.5.0](https://github.com/Endeavoury/ArchiYAML/releases/tag/v2.5.0)

Shared workspaces and distribution. Collaborate with individual edit tokens, live revision updates, conflict detection and activity history. Download standalone CLI builds for Linux, macOS and Windows.

## [2.4.0](https://github.com/Endeavoury/ArchiYAML/releases/tag/v2.4.0)

Governance and Git. Score model quality, audit policy violations, export HTML reports, compare Git revisions, prepare pull request summaries and validate staged models.

## [2.3.0](https://github.com/Endeavoury/ArchiYAML/releases/tag/v2.3.0)

Editor integration. Install the VS Code extension and use the language server for completion, hover definitions, diagnostics, relationship suggestions and live diagram preview.

## [2.2.0](https://github.com/Endeavoury/ArchiYAML/releases/tag/v2.2.0)

Interactive diagrams. Generate Mermaid and JSON diagrams, compare exported models, switch themes, navigate the minimap, drag elements and present a view full screen.

## [2.1.0](https://github.com/Endeavoury/ArchiYAML/releases/tag/v2.1.0)

Project tools and architecture intelligence. Create a model from five validated templates, navigate dependencies, find cycles and bottlenecks, migrate YAML, edit multiple objects and watch validation results.

## [2.0.0](https://github.com/Endeavoury/ArchiYAML/releases/tag/v2.0.0)

**The rename makes this a major release.** Scripts using the previous CLI name and YAML resources using the previous namespace will fail until updated.

- Run `archiyaml` and use `import archiyaml` in Python. Update environment variables to use the `ARCHIYAML_` prefix.
- Use `apiVersion: archiyaml/v1` for versioned resources. The resource format stays at v1. The compact identifiers `architecture/v1` and `architecture/v2` are unchanged.
- Update catalog references, decision properties, skill names, container images and Helm deployments. [Follow the migration guide](docs/migration.md#rename-the-cli-and-resource-namespace) before upgrading.

## [1.1.0](https://github.com/Endeavoury/ArchiYAML/releases/tag/archiyaml-v1.1.0)

- Browse models in a full-screen [terminal interface](docs/cli.md) and create, edit, rename, clone and delete YAML records and views.
- Explore relationships, query metadata, generate views, inspect model quality and preview changes in a local browser.
- Add validated editor drafts, local undo and redo, named snapshots, project contexts and shell completion. Commands default to `architecture.yaml`.
- The CLI now stores edit history outside the project. See [history and privacy](docs/cli.md#quality-and-history) before editing sensitive models.

## [1.0.1](https://github.com/Endeavoury/ArchiYAML/releases/tag/archiyaml-v1.0.1)

- Choose SVG, PNG or PDF from a single Export button in the viewer.

## [1.0.0](https://github.com/Endeavoury/ArchiYAML/releases/tag/archiyaml-v1.0.0)

- Publish [1.x compatibility guarantees](https://github.com/Endeavoury/ArchiYAML/blob/v1.1.0/docs/compatibility.md#1x-compatibility-contract) and the CLI, REST and MCP interface snapshot.
- Add a [shared workspace](docs/workspace.md) with revision checks, layout editing, history, rollback and an opt-in local MCP editor.
- Enable view-scoped AI questions with a local Ollama model and EC2 discovery from the AWS CLI or saved inventory.
- Improve narrow-screen controls, PDF handling, policy diagnostics and XML import checks. See [migration notes](docs/migration.md) before upgrading.

## [1.0.0-rc.1](https://github.com/Endeavoury/ArchiYAML/releases/tag/archiyaml-v1.0.0-rc.1)

- Preview SQLite collaboration, local MCP editing, AI chat and AWS inventory reconciliation.

## [0.9.0](https://github.com/Endeavoury/ArchiYAML/releases/tag/archiyaml-v0.9.0)

- Add policy checks, quality reports, diagram downloads and ArchiMate XML exchange.

## [0.8.0](https://github.com/Endeavoury/ArchiYAML/releases/tag/archiyaml-v0.8.0)

- Compare models by stable ID and link architectural decisions to records.

## [0.7.0](https://github.com/Endeavoury/ArchiYAML/releases/tag/archiyaml-v0.7.0)

- Trace bounded dependency paths across layers with the CLI, API, viewer and five new MCP tools.

## [0.6.0](https://github.com/Endeavoury/ArchiYAML/releases/tag/archiyaml-v0.6.0)

- Add project starters, structured diagnostics and verified relationship checks.

- The release workflow retries Helm uploads and compares the registry download with the tested package.
- The README displays CI, release, CodeQL and dependency audit badges.
- Contributor templates, architecture diagrams and operating guides are available from the [documentation index](README.md#documentation).

## [0.5.0](https://github.com/Endeavoury/ArchiYAML/releases/tag/archiyaml-v0.5.0)

- Raised minimum versions for Python dependencies including PyYAML, jsonschema, Flask and Uvicorn. Reinstall dependencies when upgrading a source checkout.
- Updated the viewer build to Node 26 and the web server to Caddy 2.11. The Angular build remains on TypeScript 6.0.x.
- Updated GitHub Actions, added release security records and improved detection of changed Pages files.

## [0.4.1](https://github.com/Endeavoury/ArchiYAML/releases/tag/archiyaml-v0.4.1)

- Moved browser uploads into request memory and introduced dependency audits before publication.
- Added a project picker to the public demos. Stable releases publish both examples to GitHub Pages.

## [0.4.0](https://github.com/Endeavoury/ArchiYAML/releases/tag/archiyaml-v0.4.0)

- Added the Google example alongside the Intelligence Cycle and made Google the default project.
- Adopted the [source-available license](LICENSE.md). Review the terms shipped with each version.

## [0.2.1](https://github.com/Endeavoury/ArchiYAML/releases/tag/archiyaml-v0.2.1)

- Grouped implementation files under `src/` and reorganized the documentation. Check paths in local scripts.

## [0.2.0](https://github.com/Endeavoury/ArchiYAML/releases/tag/archiyaml-v0.2.0)

- Introduced the Angular viewer and expanded the system-level modeling example.

## [0.1.0](https://github.com/Endeavoury/ArchiYAML/releases/tag/archiyaml-v0.1.0)

- First tagged distribution of the CLI, Docker images, Helm chart and client skills.
