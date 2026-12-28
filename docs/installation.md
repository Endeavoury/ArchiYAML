# Install ArchiYAML

Choose one route. The CLI can validate and export models on its own. Docker Compose adds a viewer, REST and MCP. Helm runs the services in an existing Kubernetes cluster.

## Run from a checkout

Run these commands from the repository root with Docker and the Compose plugin.

```sh
docker compose up --build -d --wait
docker compose ps
curl -fsS http://127.0.0.1:8080/api/projects
```

Open [the viewer](http://127.0.0.1:8080/). The default setup lists `google.yaml`. To stop this stack, run `docker compose down`. See [configuration](configuration.md) for a different directory or ports and [examples](examples.md) for the two-project setup.

## Install the CLI

Use Python 3.11 or newer. From a checkout in a POSIX shell, run the following.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install .
archiyaml validate tests/fixtures/orders.yaml --strict
```

A successful validation exits with status zero. On Windows, activate the environment with `.\.venv\Scripts\Activate.ps1` in PowerShell. For an installed release, follow the [wheel download and verification steps](releases.md#download-a-version) and [wheel installation](releases.md#install-the-skills).

## Deploy release packages

| Environment | Procedure | Check |
| --- | --- | --- |
| Docker without a checkout | [Load the two release archives](releases.md#docker) | Populate the model directory and check the API listing. |
| Kubernetes | [Install the chart](releases.md#kubernetes-and-helm) using Helm and a configured cluster context. | Mount a claim with model files and port-forward the services. |
| Static preview | [Build the site](viewer.md#github-pages) with the CLI and Node.js. | Serve the generated directory over HTTP and open both examples. |

Review the [security boundaries](security-architecture.md) before granting other people access. For failures, see [troubleshooting](troubleshooting.md).

## VS Code and YAML language server

Install the CLI on your PATH, then install the VSIX from the matching GitHub release. Reload VS Code and open a trusted workspace. The extension activates for `architecture.yaml`, `*.archiyaml.yaml` and YAML files under `elements/`. Run **ArchiYAML: Open Live Diagram** from the Command Palette for a browser preview that refreshes on save.

```sh
code --install-extension archiyaml-2.6.4.vsix
```

Hover over a kind for its definition. Complete a `kind:` value to see documented kinds. Open both endpoint files, put `source` and `target` below the relationship kind and invoke completion again to see locally verified relationships. Diagnostics check the current buffer. Run `archiyaml validate --strict` for cross-file checks.

Other editors can launch `archiyaml lsp` over standard input and output with full-document synchronization. The extension contributes bundled schemas to the Red Hat YAML extension. For clients with custom SchemaStore support, configure the [ArchiYAML catalog](../src/contract/schemastore.json) as an additional catalog. This catalog is hosted by the project.

To build the extension from the repository root, run `npm ci --prefix src/vscode` followed by `npm run package --prefix src/vscode`. The output is `src/vscode/dist/archiyaml.vsix`.

## Desktop downloads

Download the assets for [2.6.4](https://github.com/Endeavoury/ArchiYAML/releases/tag/v2.6.4) into an empty directory and follow the [checksum instructions](releases.md#download-a-version). Choose the CPU and operating system matching your computer. The standalone CLI includes the local viewer and templates. Use the Python package with API dependencies for the MCP workspace editor.

- On Linux x86-64 or Intel macOS, extract the corresponding native `.tar.gz` archive. Place the executable `archiyaml` on your PATH.
- On Windows x64, download the standalone executable and rename it to `archiyaml.exe` in a directory on your PATH. Alternatively, with local manifests enabled, use `winget install --manifest .\Endeavoury.ArchiYAML.yaml`.
- On Apple silicon or other systems with pipx, run `pipx install ./archiyaml-2.6.4-py3-none-any.whl` with Python 3.11 or newer.
- For Homebrew on Intel macOS or Linux x86-64, copy the verified formula to a local tap. The example creates the tap once.

```sh
brew tap-new local/archiyaml
cp archiyaml.rb "$(brew --repository local/archiyaml)/Formula/archiyaml.rb"
brew install local/archiyaml/archiyaml
archiyaml --version
```

These installation methods use GitHub release assets. No public package index, marketplace registration or OS code signing is assumed.
