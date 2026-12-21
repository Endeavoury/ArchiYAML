# ArchiYAML

[![CI and release](https://github.com/Endeavoury/ArchiYAML/actions/workflows/test.yml/badge.svg?branch=master)](https://github.com/Endeavoury/ArchiYAML/actions/workflows/test.yml)
[![Latest release](https://img.shields.io/github/v/release/Endeavoury/ArchiYAML)](https://github.com/Endeavoury/ArchiYAML/releases/latest)

**Architecture as code in YAML.** Define elements in YAML, review changes in Git and explore the same model across enterprise, domain, solution and system views.

[Live demo](https://endeavoury.github.io/ArchiYAML/) · [Getting started](docs/getting-started.md) · [Type reference](docs/reference.md) · [Releases](https://github.com/Endeavoury/ArchiYAML/releases) · [Contribute](#contribute)

## How it works

Each element lives in its own YAML file. Relationships use stable IDs and views select files by name. Rename a service once and every diagram that uses it updates. Layout and styling stay in the view.

The Python library and CLI validate models and export JSON. The web viewer renders interactive diagrams. Applications can query the REST API, and AI agents can explore the same model through read-only MCP tools.

## Quick start

From the repository root, run the [Intelligence Cycle example](example/intelligence/README.md) with Docker Compose.

```sh
ARCHYAML_MODELS=./example/intelligence docker compose up --build -d --wait
```

Open [the local viewer](http://127.0.0.1:8080/#view/foundry-functions). Select **Link claims to observations** and follow **Other views** to see which records it reads. Stop the services with `docker compose down`.

To work from the command line, use Python 3.11+ in a virtual environment.

```sh
python -m pip install .
archyaml validate tests/fixtures/orders.yaml --strict
archyaml view tests/fixtures/orders.yaml overview --json
```

## Documentation

| Task | Guides |
| --- | --- |
| Create a model | [First diagram](docs/getting-started.md) · [YAML resources](docs/resources.md) · [73 templates](docs/reference.md) |
| Check a model | [Validation coverage](docs/sources.md) · [Troubleshooting](docs/getting-started.md#troubleshooting) |
| Explore diagrams | [Viewer and SVG export](docs/viewer.md) · [Intelligence Cycle walkthrough](example/intelligence/README.md) |
| Build integrations | [Python library](docs/interfaces.md) · [REST API](docs/api.md) · [MCP](docs/mcp.md) |
| Work with agents | [Codex and Claude Code skills](docs/getting-started.md#create-diagrams-from-a-prompt) |
| Deploy | [Docker, Helm and release packages](docs/releases.md) · [GitHub Pages](docs/viewer.md#github-pages) |

## Development

See the [repository layout](docs/CONTRIBUTING.md#repository-layout) and [development setup](docs/CONTRIBUTING.md#development-setup) for the backend, frontend, YAML contract and agent skills.

## Contribute

[Report an issue](https://github.com/Endeavoury/ArchiYAML/issues) or [open a pull request](https://github.com/Endeavoury/ArchiYAML/compare). The [contributing guide](docs/CONTRIBUTING.md) explains how to run tests, regenerate schemas and verify changes.

## License

ArchiYAML is **source-available** under the [ArchiYAML Source-Available License 1.0](LICENSE). You can run and modify it internally, contribute changes and share your own models, reports and diagrams.

Separate products, redistribution outside the license and hosted services for third parties require **prior written permission**. [Request permission](https://github.com/Endeavoury/ArchiYAML/issues/new?title=Licensing%20request) before proceeding.

ArchiMate® is a registered trademark of The Open Group. ArchiYAML is an independent project that references the ArchiMate 3.2 specification. No certification or endorsement by The Open Group is claimed. See [sources and attribution](docs/sources.md).
