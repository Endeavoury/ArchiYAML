# ArchiYAML

[![CI/CD](https://github.com/Endeavoury/ArchiYAML/actions/workflows/test.yml/badge.svg?branch=master)](https://github.com/Endeavoury/ArchiYAML/actions/workflows/test.yml)
[![Latest release](https://img.shields.io/github/v/release/Endeavoury/ArchiYAML)](https://github.com/Endeavoury/ArchiYAML/releases/latest)
[![CodeQL](https://github.com/Endeavoury/ArchiYAML/actions/workflows/github-code-scanning/codeql/badge.svg?branch=master)](https://github.com/Endeavoury/ArchiYAML/actions/workflows/github-code-scanning/codeql)
[![Security](https://img.shields.io/github/check-runs/Endeavoury/ArchiYAML/master?nameFilter=security%20%2F%20audit&label=Security)](SECURITY.md#github-security-checks)

**Architecture as code in YAML.** Define elements in YAML, review changes in Git and explore the same model across enterprise, domain, solution and system views.

[Product website](https://archiyaml.com/) · [How it works](https://archiyaml.com/how-it-works/) · [CLI examples](https://archiyaml.com/cli/) · [Demos](https://archiyaml.com/demos/) · [Documentation](https://archiyaml.com/documentation/) · [Google demo](https://archiyaml.com/google/) · [US Intelligence demo](https://archiyaml.com/intelligence/) · [Guide index](docs/README.md) · [Getting started](docs/getting-started.md) · [Type reference](docs/reference.md) · [Releases](https://github.com/Endeavoury/ArchiYAML/releases) · [Contribute](#contribute)

**2.0.0 is a major release because the CLI and YAML namespace changed.** Use `archiyaml` and `apiVersion: archiyaml/v1`. If your project uses the original pre-2.0 namespace, see the [migration guide](docs/migration.md#rename-the-cli-and-resource-namespace).

## How it works

Each element lives in its own YAML file. Relationships use stable IDs and views select files by name. Rename a service once and every diagram that uses it updates. Layout and styling stay in the view.

The Python library and CLI validate models and export JSON. The web viewer renders interactive diagrams. Applications can query the REST API, and AI agents can explore the same model through read-only MCP tools.

## Explore 2.7

Run [`archiyaml scan`](docs/cli.md#scan-a-codebase) in a .NET, Java, Python, Go, Node.js, React or Angular repository to generate an Application Structure viewpoint, a technology view and a combined overview in `architecture.yaml` at the scanned project root. The scanner groups API operations, UI connections, background jobs and data objects. Preview with `archiyaml scan --dry-run` or request a dependency inventory with `archiyaml scan --packages`.

Start with `archiyaml wizard` or `archiyaml init --template microservices`. Try `archiyaml explore`, `archiyaml diagram --viewpoint overview` and `archiyaml score`. See [shared editing](docs/workspace.md#individual-editors), [desktop downloads](docs/installation.md#desktop-downloads), [VS Code](docs/installation.md#vs-code-and-yaml-language-server) and [Git review](docs/governance.md#git-review).

| Goal | Start here |
| --- | --- |
| Scan a codebase or look up a command | [Project scanner](docs/scanner.md) · [CLI command reference](docs/commands.md) |
| Edit YAML, explore dependencies and undo changes | [Terminal UI and CLI guide](docs/cli.md) · [Local browser preview](docs/cli.md#local-browser-preview) |
| Generate YAML and trace business impact | [Claude Code and Codex walkthrough](docs/demo/README.md) · [Cross-layer queries](docs/mcp.md#cross-layer-analysis) |
| Review changes in Git | [Semantic diff and pull request example](docs/mcp.md#review-two-revisions) · [Decision template](docs/decision-template.md) |
| Check standards and exchange diagrams | [Policy, quality dashboard, PNG, PDF and XML](docs/governance.md) |
| Collaborate on a shared model | [SQLite workspace, layout edits, local MCP writer, AI chat and EC2 inventory](docs/workspace.md) |

## Quick start

Docker Compose opens the [Google example](example/google/README.md) by default. From the repository root, start the viewer.

```sh
docker compose up --build -d --wait
```

Open [the local viewer](http://127.0.0.1:8080/) to see Google businesses, then follow the [reader journey](http://127.0.0.1:8080/?project=google.yaml#view/overview). In [Duplicate change rehearsal](http://127.0.0.1:8080/?project=google.yaml#view/retry), select **Check notice history** and use **Connections** to see how the bookshop avoids sending a second notice. Stop the services with `docker compose down`.

To work from the command line, use Python 3.11+ in a virtual environment.

```sh
python -m pip install .
archiyaml validate example/google/google.yaml --strict
archiyaml view example/google/google.yaml overview --json
archiyaml impact docs/demo/orders.yaml runtime --target reliable
```

Run `archiyaml` in your project directory for an overview. Commands use `./architecture.yaml` by default. Run [`archiyaml edit`](docs/getting-started.md#open-yaml-in-vi) to open the model in `vi`. To specify another model, use a command such as `archiyaml list object example/google/google.yaml`. The [CLI editing walkthrough](docs/getting-started.md#edit-yaml-from-the-cli) shows how to add, edit and delete objects and relationships in a copy of a project.

## Draft a model in the terminal

[ArchiYAML Chat](docs/chat.md) is available in 2.7.0 and later. After [installing the CLI](docs/installation.md), run the following command and choose OpenAI, Claude, Gemini or an OpenAI-compatible endpoint.

```sh
archiyaml chat
```

Describe a system, inspect the validated YAML with `/show` and save a new project with `/save orders`. In 2.7.1, run `archiyaml chat setup` to pick a default model using your provider key. Type [`/model`](docs/chat.md#switch-models-during-a-conversation) inside chat to switch models for that session.

## Example

[Order tracking](docs/kinds/ApplicationService/README.md#example) provides a service to [Fulfill order](docs/kinds/BusinessProcess/README.md#example). The [Serving relationship](docs/kinds/Serving/README.md#example) points from the provider to the process that uses it.

Browse [all 73 ArchiMate guides and YAML examples](docs/kinds/README.md) or go directly to [junctions](docs/kinds/README.md#junctions) and [relationships](docs/kinds/README.md#relationships).

## Explore both examples

The [Google example](example/google/README.md) follows a bookstore event across Google products and a fictional booking application. The [Intelligence Cycle](example/intelligence/README.md) follows an assessment of a storm-damaged port. Both use the same four architecture levels and 25 recommended viewpoints.

Use the examples override with a recent Docker Compose installation to load both projects in the same viewer.

```sh
docker compose -f compose.yaml -f compose.examples.yaml up --build -d --wait
```

Open [Google](http://127.0.0.1:8080/?project=google.yaml#view/overview) or [US Intelligence](http://127.0.0.1:8080/?project=intelligence.yaml#view/overview). Use the project picker to switch between them.

## Documentation

| Task | Guides |
| --- | --- |
| Get started | [Installation](docs/installation.md) · [First diagram](docs/getting-started.md) · [FAQ](FAQ.md) · [Glossary](docs/glossary.md) |
| Create a model | [Modeling guidelines](docs/modeling-guidelines.md) · [YAML resources](docs/resources.md) · [73 templates](docs/reference.md) |
| Check a model | [ArchiMate coverage](docs/archimate-compliance.md) · [Validation evidence](docs/sources.md) · [Troubleshooting](docs/troubleshooting.md) |
| Explore diagrams | [Viewer](docs/viewer.md) · [Policies, quality and export](docs/governance.md) · [Compare examples](docs/examples.md) · [Example disclaimer](DISCLAIMER.md) |
| Build integrations | [Python library](docs/interfaces.md) · [REST API](docs/api.md) · [MCP](docs/mcp.md) · [Claude Code, Codex and live MCP demo](docs/demo/README.md) · [Shared workspace, AI chat and AWS](docs/workspace.md) · [AI integration](docs/ai-integration.md) · [Prompt walkthrough](docs/getting-started.md#create-diagrams-from-a-prompt) |
| Understand the system | [Architecture diagrams](ARCHITECTURE.md) · [Decision records](docs/architecture-decisions.md) · [Security architecture](docs/security-architecture.md) |
| Deploy | [Configuration](docs/configuration.md) · [Docker and Helm](docs/releases.md) · [GitHub Pages](docs/viewer.md#github-pages) |
| Upgrade | [Changelog](CHANGELOG.md) · [Compatibility](docs/compatibility.md) · [Migration](docs/migration.md) · [Security status](SECURITY.md#security-status-by-release) |

## Development

Edit the homepage in [`index.html`](index.html) and [`site/`](site/). The [site builder](src/frontend/site/) generates the features, CLI, demos, walkthrough and documentation pages. The [demos page](https://archiyaml.com/demos/) reuses the two homepage cards. To group a new guide by topic, add its path to [the documentation index](src/frontend/site/documentation.js). The build reads the [delivery model](docs/demo/delivery/architecture.yaml) and every Markdown file tracked by Git. Stage new guides before building.

With the CLI installed, run `npm ci --prefix src/frontend` to install the Markdown, Mermaid and YAML renderers. Run `npm run pages --prefix src/frontend` to build the site and `npm test --prefix src/frontend` to run the Node and jsdom tests in `src/frontend/test/*.test.js`. [Preview the generated site](docs/viewer.md#github-pages) to check the tour, documentation and demos.

See the [repository layout](docs/CONTRIBUTING.md#repository-layout) and [development setup](docs/CONTRIBUTING.md#development-setup) for the backend, frontend, YAML contract and agent skills.

Run `python -m pytest -q tests/test_documentation.py` after installing the [development dependencies](docs/CONTRIBUTING.md#development-setup) to check links, CLI examples and reference coverage.

Use the [testing guide](docs/testing.md) to choose a suite and the [release checklist](docs/verification.md) to verify packages.

## Contribute

[Get support](SUPPORT.md) · [Accessibility](ACCESSIBILITY.md) · [Roadmap](ROADMAP.md) · [Contributing guide](docs/CONTRIBUTING.md) · [Open a pull request](https://github.com/Endeavoury/ArchiYAML/compare)

[Governance](GOVERNANCE.md) · [Maintainers](MAINTAINERS.md) · [Code of conduct](CODE_OF_CONDUCT.md) · [Acknowledgements](ACKNOWLEDGEMENTS.md)

## License

ArchiYAML is **source-available** under the [ArchiYAML Source-Available License 1.0](LICENSE.md). You can run and modify it internally, contribute changes and share your own models, reports and diagrams.

Separate products, redistribution outside the license and hosted services for third parties require **prior written permission**. [Request permission](https://github.com/Endeavoury/ArchiYAML/issues/new?title=Licensing%20request) before proceeding.

ArchiMate® is a registered trademark of The Open Group. ArchiYAML is an independent project that references the ArchiMate 3.2 specification. No certification or endorsement by The Open Group is claimed. See [sources and attribution](docs/sources.md).

### Editor development

Install the project CLI and Node.js 22.22.3 or later on the supported Node lines. Run `npm ci --prefix src/vscode` and `npm run package --prefix src/vscode` to build the [VS Code extension](docs/installation.md#vs-code-and-yaml-language-server). Run `python -m pytest -q tests/test_language.py` to exercise the language server.

### Standalone builds

In a fresh Python 3.12 environment, install `python -m pip install . pyinstaller==6.22.3` and additionally `windows-curses` on Windows. Run `python tools/build_native.py` from the repository root to build and smoke-test the local CLI under `dist/native/`. The release workflow combines the three native builds using `tools/installers.py`. Test the manifest generation with `python -m pytest -q tests/test_release.py`.
