# Repository Guidelines

## Project Structure

The CLI entry point is `archiyaml.cli:main` in `src/backend/archiyaml/`. REST and MCP live in `src/backend/api/`, the Angular viewer in `src/frontend/` and the editor extension in `src/vscode/`. See the [repository layout](docs/CONTRIBUTING.md#repository-layout) for contracts, skills and examples. Keep setup and entry points current in `README.md`.

## Local Development and Checks

Use Python 3.11+ in a virtual environment. From the repository root, install with `python -m pip install -e '.[test,api]'` and run `python -m pytest -q`. See [testing](docs/testing.md) for example, frontend and release checks.

- `git status --short` lists modified and untracked files.
- `git diff` shows unstaged edits to tracked files.
- `git diff --cached` shows the exact changes staged for commit, including newly added files.
- `git diff --cached --check` flags whitespace errors and leftover conflict markers in staged changes.

When introducing a build or test tool, add the commands to install dependencies, run locally, and execute tests to `README.md`. Verify them from a clean checkout.

## Style and Naming

Use Markdown headings in logical order, with one top-level title per document. Put commands, paths, and filenames in backticks. Use fenced code blocks for multiline examples and label them with the relevant language. Check Python with `ruff check src tools tests` and `ruff format --check src tools tests`.

## Testing Guidelines

Preview changed Markdown and follow any new instructions from the repository root. Check that relative links resolve and example commands produce the stated results. When adding executable code, include tests for expected behavior and likely failure cases. Document the chosen test framework and file naming convention alongside the test command.

## Commits and Pull Requests

Use a short imperative subject that names the change, such as `Document local setup in README`.

In each pull request, explain the change, why it is useful, and how you verified it. Link related issues when available. Include a rendered preview if formatting is central to the change.
