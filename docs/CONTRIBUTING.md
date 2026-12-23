# Contributing to ArchiYAML

Choose a [bug report](../.github/ISSUE_TEMPLATE/bug_report.md), [feature request](../.github/ISSUE_TEMPLATE/feature_request.md) or [documentation improvement](../.github/ISSUE_TEMPLATE/documentation.md) through [GitHub issues](https://github.com/Endeavoury/ArchiYAML/issues/new/choose). For a bug, include the smallest YAML project that reproduces it, the version, the command you ran and what you expected. Remove sensitive model data.

## Repository layout

| Project | Contents |
| --- | --- |
| [src/frontend](../src/frontend) | Angular viewer, diagram renderer and browser tests |
| [src/backend](../src/backend) | Python library and CLI in `archiyaml/`, REST and MCP servers in `api/` |
| [src/contract](../src/contract) | Shared type catalog, validation rules, schemas and YAML templates |
| [src/skill](../src/skill) | Authoring and context skills linked from `.agents/skills` and `.claude/skills` |
| [example/intelligence](../example/intelligence) | Standalone Intelligence Cycle model, diagrams, exports and example tests |
| [example/google](../example/google) | Google product portfolio, Lantern Books exercise, exports and tests |

Run commands from the repository root. Shared tests, generation tools and Helm charts live in [tests](../tests), [tools](../tools) and [charts](../charts). Compose defaults to the Google example. Set `ARCHIYAML_MODELS=./models` to serve local models or point the variable at another project directory.

## Development setup

Use Python 3.11 or newer. For frontend work, see the [Node.js requirements](viewer.md#development). Run these commands from the repository root.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[test,api]'
python -m pytest -q
ruff check src tools tests
ruff format --check src tools tests
```

## Check your changes

| Area | Verification |
| --- | --- |
| Python library, REST or MCP | Add a regression test in `tests/test_*.py`. Run `python -m pytest -q`. |
| Viewer | Run `npm ci --prefix src/frontend`, then `npm test --prefix src/frontend`. Check the [Docker viewer](viewer.md) and include a screenshot for visible changes. |
| Example | Follow the [Intelligence Cycle checks](../example/intelligence/README.md#edit-and-verify) or [Google checks](../example/google/README.md#edit-and-verify) to validate all views and refresh exports. |
| Distribution | Run the [release checks](verification.md). Install Helm to exercise chart tests locally. |

## Update the YAML contract

Edit [the catalog](../src/contract/catalog.yaml) for vocabulary changes. Update the worked scenarios in [`tools/kind_docs.py`](../tools/kind_docs.py) when adding or changing examples. Regenerate the schemas, templates, [individual guides](kinds/README.md), reference and sample exports. Commit generated changes together. The generator validates the registry against [its schema](../src/contract/catalog.schema.json). Tests in `tests/test_*.py` check every snippet in a model and compare regenerated files byte for byte. Run `python tools/verify_rules.py` separately with network access to audit the pinned relationship data.

```sh
PYTHONPATH=src/backend python tools/generate.py
python -m pytest -q
```

## Contribution terms

Read the [project license](../LICENSE.md) before submitting code, documentation or examples. You retain your copyright and grant the rights described under **Permitted uses**. Submit only material you are authorized to contribute. Reference The Open Group’s publications by link or page number and keep restricted copies out of the repository.

## Open a pull request

Complete the [pull request template](../.github/PULL_REQUEST_TEMPLATE.md). Use a short imperative commit subject. Describe the problem, explain the change, link any related issue and list the checks you ran. Document any changes to file formats, CLI behavior or API responses. Keep unrelated changes out of the pull request.
