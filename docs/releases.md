# ArchiYAML releases

The [CI and release workflow](../.github/workflows/test.yml) publishes stable versions on pushes of matching `vMAJOR.MINOR.PATCH` tags. Branch pushes, pull requests and manual runs never publish. A manual run also archives both tested Linux AMD64 images for a dry run.

## Licensing

Review the [source-available license](../LICENSE.md) for this revision before deploying. Internal hosting is permitted. Obtain written permission before offering a hosted service to third parties. Check the terms shipped with the specific version you use.

## Download a version

The CLI and YAML namespace rename makes 2.0.0 a major release. [Migrate existing projects](migration.md#rename-the-cli-and-resource-namespace) before upgrading.

Download [2.6.4](https://github.com/Endeavoury/ArchiYAML/releases/tag/v2.6.4) into an empty directory with the GitHub CLI.

```sh
version=2.6.4
gh release download "v$version" --repo Endeavoury/ArchiYAML
sha256sum -c SHA256SUMS
```

The current release includes the [VS Code extension and desktop downloads](installation.md#desktop-downloads), two Docker archives, the Helm chart, the Python CLI wheel, separate Codex and Claude Code skill ZIPs, image digest references in `images.txt`, and SHA-256 checksums. No example or private model data is bundled.

## Historical builds

Versions 0.1.0 through 1.1.0, including 1.0.0-rc.1, were rebuilt from their original Git tags with the `archiyaml` CLI, package names and YAML namespace. These builds retain their original features. Use the [changelog](../CHANGELOG.md) to choose a download.

For example, the original `v1.1.0` tag preserves the source before the rename. The [reissue tag](https://github.com/Endeavoury/ArchiYAML/tree/archiyaml-v1.1.0) contains the renamed code. The [reissued release](https://github.com/Endeavoury/ArchiYAML/releases/tag/archiyaml-v1.1.0) uses the tag `archiyaml-v1.1.0`. The wheel, container images and Helm chart still use version `1.1.0`.

```sh
version=1.1.0
gh release download "archiyaml-v$version" --repo Endeavoury/ArchiYAML
sha256sum -c SHA256SUMS
```

Use the new download URLs and checksums for these builds. For 2.0.0 and newer, use the standard `v` tag shown above.

## Docker

Load the downloaded images or pull their equivalents from GitHub Container Registry. Use a dedicated directory containing project manifests and element folders. Both ports bind to loopback.

```sh
docker load -i "archiyaml-api-$version-linux-amd64.tar.gz"
docker load -i "archiyaml-web-$version-linux-amd64.tar.gz"
mkdir -p models
docker network create archiyaml
docker run -d --name api --network archiyaml -p 127.0.0.1:8000:8000 \
  -v "$PWD/models:/models:ro" "ghcr.io/endeavoury/archiyaml-api:$version"
docker run -d --name web --network archiyaml -p 127.0.0.1:8080:8080 \
  "ghcr.io/endeavoury/archiyaml-web:$version"
```

Open [the viewer](http://127.0.0.1:8080) or query [the API](http://127.0.0.1:8000/api). Use the API port for MCP. Uploaded files are temporary and unavailable through MCP.

## Kubernetes and Helm

Install the [chart](../charts/archiyaml) from the downloaded archive or the OCI registry. Use one of these commands with an existing Kubernetes context.

```sh
helm upgrade --install archiyaml "./archiyaml-$version.tgz" --wait
helm upgrade --install archiyaml oci://ghcr.io/endeavoury/charts/archiyaml --version "$version" --wait
```

The chart creates two Deployments and internal ClusterIP Services. Only the API mounts model files. By default the directory is empty. Set `--set models.existingClaim=my-models` for an existing persistent volume claim. Optionally add `--set models.subPath=projects`. The unprivileged process needs read access to regular files. Use `--set 'imagePullSecrets[0].name=registry'` for private images. Override `api.repository` and `web.repository` to use a mirror. See [values.yaml](../charts/archiyaml/values.yaml).

Forward each port in its own terminal.

```sh
kubectl port-forward svc/archiyaml-web 8080:8080
kubectl port-forward svc/archiyaml-api 8000:8000
```

Model reads require no credentials. [Workspace edits](workspace.md#individual-editors) require a bearer token when enabled. Restrict network access to trusted clients. An MCP client in the same namespace can use `http://archiyaml-api:8000/mcp` for this release name. The chart sets `ARCHIYAML_MCP_HOST` to the exact API service host and port.

## Install the skills

From a target workspace, extract the ZIP for your client. The following commands assume the downloads are in the current directory. The authoring skill uses Python 3.11+ and the matching CLI. The context skill only needs a configured MCP client.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install "archiyaml-$version-py3-none-any.whl"
unzip -n "archiyaml-codex-skills-$version.zip"
unzip -n "archiyaml-claude-skills-$version.zip"
```

The commands skip existing files. For upgrades, review existing skill directories before replacing them. Merge the server entry from `archiyaml-mcp.example.toml` into Codex configuration or from `archiyaml-mcp.example.json` into Claude Code's project `.mcp.json`. Check the endpoint against the [MCP guide](mcp.md). Start a new client session in the workspace.

| Task | Codex | Claude Code |
| --- | --- | --- |
| Create or edit local models | `$archiyaml` | `/archiyaml` |
| Read architecture through MCP | `$archiyaml-context` | `/archiyaml-context` |

Try “Which processes depend on Order tracking? Cite the relationship IDs and views.” The context skill reads the mounted workspace. It cannot change model files.

## Publish a release

1. Set the same stable version in [pyproject.toml](../pyproject.toml) and both `version` and `appVersion` in [Chart.yaml](../charts/archiyaml/Chart.yaml).
2. In `src/vscode/`, run `npm version X.Y.Z --no-git-tag-version` with the target version. Check the [extension manifest](../src/vscode/package.json) and both the top-level and root package versions in the [lockfile](../src/vscode/package-lock.json).
3. Update the changelog, installation examples, release links and workflow release notes. Add a row to the [security status table](../SECURITY.md#security-status-by-release) with the audit result and upgrade guidance.
4. Run the preflight below from the repository root with the [development dependencies](CONTRIBUTING.md#development-setup) and Helm installed. The release script checks Python and Helm versions. The documentation tests also check the VS Code versions.

```sh
python tools/release.py
python -m pytest -q tests/test_documentation.py tests/test_release.py
helm lint --strict charts/archiyaml
```

Commit and push the changes. Wait for branch CI to pass. Use **Actions → CI and release → Run workflow** to test packaging without publication.

Tag the tested commit and push that tag to publish. Verify the dependency audit on the tag and link its workflow run from the security status table.

```sh
version=$(python tools/release.py)
git tag -a "v$version" -m "Release ArchiYAML $version"
git push origin "v$version"
```

The publishing job has write access to contents and packages. It uses GitHub's built-in token. Restrict tag creation to maintainers. Publishing first pushes the tested images and chart, then creates the release with downloaded artifacts and generated notes. Inspect the registry before retrying an interrupted run. Never move an existing release tag.

[GitHub defaults new registry packages to private visibility](https://docs.github.com/en/packages/working-with-a-github-packages-registry/working-with-the-container-registry). Check visibility for each image and the chart before announcing anonymous pulls. Downloadable archives can also be loaded without registry access. This workflow does not deploy to a cluster.

## Publish the Pages demos

After a successful stable tag run of **CI and release**, the [Release demo workflow](../.github/workflows/pages.yml) builds both examples from the latest stable tag and checks them against the exported models. It publishes the [seven-layer tour](https://archiyaml.com/), [features](https://archiyaml.com/features/), [how it works](https://archiyaml.com/how-it-works/), [CLI examples](https://archiyaml.com/cli/) and [documentation library](https://archiyaml.com/documentation/) with actions for [Google](https://endeavoury.github.io/ArchiYAML/google/) and [US Intelligence](https://endeavoury.github.io/ArchiYAML/intelligence/). Each **View YAML** link points to that release tag.

In **Settings → Pages**, choose **GitHub Actions** as the source. The workflow stores generated files in [`gh-pages/`](../gh-pages/) on `master`. A stable release refreshes that directory and preserves `CNAME`. Edit the root [`index.html`](../index.html), [`site/`](../site/), [site builder](../src/frontend/site/), Markdown, viewer or example sources because the next build replaces generated files. Pushes to the site directory on `master` deploy the committed snapshot directly.

If Pages serves the root of `master`, the same homepage opens there. The section and demo entry points forward visitors to the corresponding pages in `gh-pages/`, preserving query parameters and view links. Use GitHub Actions for release deployments so only generated site files are public on Pages and the deployment includes `revision.txt`.

Only `gh-pages/` is uploaded as a [Pages artifact](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages). The refresh job needs `contents: write`. Deployment needs `pages: write` and `id-token: write`. It uses `contents: read` to compare the live pages, assets and model exports with the exact commit used for packaging. The deployment runs from `master`, so the `github-pages` environment can stay restricted to that branch.

To rebuild without republishing packages, run **Actions → Release demo → Run workflow** on `master`. A manual run builds the current website and guides with the most recent released example data. Check the [deployed version for branch hosting](https://endeavoury.github.io/ArchiYAML/gh-pages/version.txt) against the release tag. For this mode, use the [site commit history](https://github.com/Endeavoury/ArchiYAML/commits/master/gh-pages/) to identify the source revision. For Actions hosting, check `version.txt` and `revision.txt` relative to the deployment URL shown in the successful workflow run. Only the Actions artifact contains `revision.txt`. When branch hosting serves the site, the workflow also compares the root entry points with that commit.

## Release candidates

A matching `vMAJOR.MINOR.PATCH-rc.N` tag publishes a GitHub prerelease with its own image tags and chart version. The wheel uses Python version spelling such as `1.0.0rc1`. Candidates skip the public Pages deployment. Verify candidate assets before creating a separate stable version commit and tag.
