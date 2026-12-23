# ArchiYAML releases

The [CI and release workflow](../.github/workflows/test.yml) publishes stable versions on pushes of matching `vMAJOR.MINOR.PATCH` tags. Branch pushes, pull requests and manual runs never publish. A manual run also archives both tested Linux AMD64 images for a dry run.

## Licensing

Review the [source-available license](../LICENSE.md) for this revision before deploying. Internal hosting is permitted. Obtain written permission before offering a hosted service to third parties. Check the terms shipped with the specific version you use.

## Download a version

Choose a tag from [GitHub Releases](https://github.com/Endeavoury/ArchiYAML/releases). For version 1.1.0, download all assets into an empty directory with the GitHub CLI.

```sh
version=1.1.0
gh release download "v$version" --repo Endeavoury/ArchiYAML
sha256sum -c SHA256SUMS
```

Each release includes two Docker archives, the Helm chart, the Python CLI wheel, separate Codex and Claude Code skill ZIPs, image digest references in `images.txt`, and SHA-256 checksums. No example or private model data is bundled.

## Docker

Load the downloaded images or pull their equivalents from GitHub Container Registry. Use a dedicated directory containing project manifests and element folders. Both ports bind to loopback.

```sh
docker load -i "archyaml-api-$version-linux-amd64.tar.gz"
docker load -i "archyaml-web-$version-linux-amd64.tar.gz"
mkdir -p models
docker network create archyaml
docker run -d --name api --network archyaml -p 127.0.0.1:8000:8000 \
  -v "$PWD/models:/models:ro" "ghcr.io/endeavoury/archyaml-api:$version"
docker run -d --name web --network archyaml -p 127.0.0.1:8080:8080 \
  "ghcr.io/endeavoury/archyaml-web:$version"
```

Open [the viewer](http://127.0.0.1:8080) or query [the API](http://127.0.0.1:8000/api). Use the API port for MCP. Uploaded files are temporary and unavailable through MCP.

## Kubernetes and Helm

Install the [chart](../charts/archyaml) from the downloaded archive or the OCI registry. Use one of these commands with an existing Kubernetes context.

```sh
helm upgrade --install archyaml "./archyaml-$version.tgz" --wait
helm upgrade --install archyaml oci://ghcr.io/endeavoury/charts/archyaml --version "$version" --wait
```

The chart creates two Deployments and internal ClusterIP Services. Only the API mounts model files. By default the directory is empty. Set `--set models.existingClaim=my-models` for an existing persistent volume claim. Optionally add `--set models.subPath=projects`. The unprivileged process needs read access to regular files. Use `--set 'imagePullSecrets[0].name=registry'` for private images. Override `api.repository` and `web.repository` to use a mirror. See [values.yaml](../charts/archyaml/values.yaml).

Forward each port in its own terminal.

```sh
kubectl port-forward svc/archyaml-web 8080:8080
kubectl port-forward svc/archyaml-api 8000:8000
```

The API has no built-in authentication. Restrict network access to trusted clients. An MCP client in the same namespace can use `http://archyaml-api:8000/mcp` for this release name. The chart sets `ARCHYAML_MCP_HOST` to the exact API service host and port.

## Install the skills

From a target workspace, extract the ZIP for your client. The following commands assume the downloads are in the current directory. The authoring skill uses Python 3.11+ and the matching CLI. The context skill only needs a configured MCP client.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install "archyaml-$version-py3-none-any.whl"
unzip -n "archyaml-codex-skills-$version.zip"
unzip -n "archyaml-claude-skills-$version.zip"
```

The commands skip existing files. For upgrades, review existing skill directories before replacing them. Merge the server entry from `archyaml-mcp.example.toml` into Codex configuration or from `archyaml-mcp.example.json` into Claude Code's project `.mcp.json`. Check the endpoint against the [MCP guide](mcp.md). Start a new client session in the workspace.

| Task | Codex | Claude Code |
| --- | --- | --- |
| Create or edit local models | `$archyaml` | `/archyaml` |
| Read architecture through MCP | `$archyaml-context` | `/archyaml-context` |

Try “Which processes depend on Order tracking? Cite the relationship IDs and views.” The context skill reads the mounted workspace. It cannot change model files.

## Publish a release

1. Set the same stable version in [pyproject.toml](../pyproject.toml) and both `version` and `appVersion` in [Chart.yaml](../charts/archyaml/Chart.yaml). Add a row to the [security status table](../SECURITY.md#security-status-by-release) with the audit result and any upgrade guidance. Commit the changes and wait for branch CI to pass.
2. Run the preflight below from the repository root with PyYAML and Helm installed. Use **Actions → CI and release → Run workflow** to test packaging without publication.
3. Tag the tested commit and push that tag to publish. Verify the dependency audit on the tag and link its workflow run from the security status table.

```sh
version=$(python tools/release.py)
helm lint --strict charts/archyaml
git tag -a "v$version" -m "Release ArchiYAML $version"
git push origin "v$version"
```

The publishing job has write access to contents and packages. It uses GitHub's built-in token. Restrict tag creation to maintainers. Publishing first pushes the tested images and chart, then creates the release with downloaded artifacts and generated notes. Inspect the registry before retrying an interrupted run. Never move an existing release tag.

[GitHub defaults new registry packages to private visibility](https://docs.github.com/en/packages/working-with-a-github-packages-registry/working-with-the-container-registry). Check visibility for each image and the chart before announcing anonymous pulls. Downloadable archives can also be loaded without registry access. This workflow does not deploy to a cluster.

## Publish the Pages demos

After a successful stable tag run of **CI and release**, the [Release demo workflow](../.github/workflows/pages.yml) builds both examples from the latest stable tag and checks them against the exported models. It publishes [Google](https://endeavoury.github.io/ArchiYAML/) at the site root and [US Intelligence](https://endeavoury.github.io/ArchiYAML/intelligence/) under `intelligence/`. Each **View YAML** link points to that release tag.

In **Settings → Pages**, choose **GitHub Actions** as the source. The workflow stores generated files in [`gh-pages/`](../gh-pages/) on `master`. A stable release refreshes that directory and preserves `CNAME`. Edit the viewer or example sources because the next build replaces generated files. Pushes to the site directory on `master` deploy the committed snapshot directly.

If Pages serves the root of `master`, `index.html` and `intelligence/index.html` forward visitors to the corresponding demos in `gh-pages/`, preserving query parameters and view links. Use GitHub Actions for release deployments so only the demo files are public on Pages and the deployment includes `revision.txt`.

Only `gh-pages/` is uploaded as a [Pages artifact](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages). The refresh job needs `contents: write`. Deployment needs `pages: write` and `id-token: write`. The deployment runs from `master`, so the `github-pages` environment can stay restricted to that branch.

To rebuild and deploy without republishing packages, run **Actions → Release demo → Run workflow** on `master`. Check [the deployed version](https://endeavoury.github.io/ArchiYAML/version.txt) against the release tag and [the site revision](https://endeavoury.github.io/ArchiYAML/revision.txt) against the commit that supplied the files.

## Release candidates

A matching `vMAJOR.MINOR.PATCH-rc.N` tag publishes a GitHub prerelease with its own image tags and chart version. The wheel uses Python version spelling such as `1.0.0rc1`. Candidates skip the public Pages deployment. Verify candidate assets before creating a separate stable version commit and tag.
