# ArchiYAML

[![CI and release](https://github.com/Endeavoury/ArchiYAML/actions/workflows/test.yml/badge.svg?branch=master)](https://github.com/Endeavoury/ArchiYAML/actions/workflows/test.yml)
[![Latest release](https://img.shields.io/github/v/release/Endeavoury/ArchiYAML)](https://github.com/Endeavoury/ArchiYAML/releases/latest)
[![CodeQL](https://github.com/Endeavoury/ArchiYAML/actions/workflows/github-code-scanning/codeql/badge.svg?branch=master)](https://github.com/Endeavoury/ArchiYAML/actions/workflows/github-code-scanning/codeql)
[![Security](https://img.shields.io/github/check-runs/Endeavoury/ArchiYAML/master?nameFilter=security%20%2F%20audit&label=Security)](SECURITY.md#github-security-checks)

**Architecture as code in YAML.** Define elements in YAML, review changes in Git and explore the same model across enterprise, domain, solution and system views.

[Google demo](https://endeavoury.github.io/ArchiYAML/) · [US Intelligence demo](https://endeavoury.github.io/ArchiYAML/intelligence/) · [Getting started](docs/getting-started.md) · [Type reference](docs/reference.md) · [Releases](https://github.com/Endeavoury/ArchiYAML/releases) · [Contribute](#contribute)

## How it works

Each element lives in its own YAML file. Relationships use stable IDs and views select files by name. Rename a service once and every diagram that uses it updates. Layout and styling stay in the view.

The Python library and CLI validate models and export JSON. The web viewer renders interactive diagrams. Applications can query the REST API, and AI agents can explore the same model through read-only MCP tools.

## Quick start

Docker Compose opens the [Google example](example/google/README.md) by default. From the repository root, start the viewer.

```sh
docker compose up --build -d --wait
```

Open [the local viewer](http://127.0.0.1:8080/) to see Google businesses, then follow the [reader journey](http://127.0.0.1:8080/?project=google.yaml#view/overview). In [Duplicate change rehearsal](http://127.0.0.1:8080/?project=google.yaml#view/retry), select **Check notice history** and use **Connections** to see how the bookshop avoids sending a second notice. Stop the services with `docker compose down`.

To work from the command line, use Python 3.11+ in a virtual environment.

```sh
python -m pip install .
archyaml validate example/google/google.yaml --strict
archyaml view example/google/google.yaml overview --json
```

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
| Create a model | [First diagram](docs/getting-started.md) · [YAML resources](docs/resources.md) · [73 templates](docs/reference.md) |
| Check a model | [Validation coverage](docs/sources.md) · [Troubleshooting](docs/getting-started.md#troubleshooting) |
| Explore diagrams | [Viewer and SVG export](docs/viewer.md) · [Google walkthrough](example/google/README.md) · [Intelligence Cycle walkthrough](example/intelligence/README.md) |
| Build integrations | [Python library](docs/interfaces.md) · [REST API](docs/api.md) · [MCP](docs/mcp.md) |
| Work with agents | [Codex and Claude Code skills](docs/getting-started.md#create-diagrams-from-a-prompt) |
| Deploy | [Docker, Helm and release packages](docs/releases.md) · [GitHub Pages](docs/viewer.md#github-pages) |

## Development

See the [repository layout](docs/CONTRIBUTING.md#repository-layout) and [development setup](docs/CONTRIBUTING.md#development-setup) for the backend, frontend, YAML contract and agent skills.

## Contribute

[Report an issue](https://github.com/Endeavoury/ArchiYAML/issues) or [open a pull request](https://github.com/Endeavoury/ArchiYAML/compare). The [contributing guide](docs/CONTRIBUTING.md) explains how to run tests, regenerate schemas and verify changes.

## License

ArchiYAML is **source-available** under the [ArchiYAML Source-Available License 1.0](LICENSE.md). You can run and modify it internally, contribute changes and share your own models, reports and diagrams.

Separate products, redistribution outside the license and hosted services for third parties require **prior written permission**. [Request permission](https://github.com/Endeavoury/ArchiYAML/issues/new?title=Licensing%20request) before proceeding.

ArchiMate® is a registered trademark of The Open Group. ArchiYAML is an independent project that references the ArchiMate 3.2 specification. No certification or endorsement by The Open Group is claimed. See [sources and attribution](docs/sources.md).
