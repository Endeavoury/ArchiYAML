# Repository Guidelines

## Project Structure

Archiyaml currently contains a root `README.md` with the project name and this contributor guide. There are no source, test, or asset directories yet. Keep the project overview and getting-started instructions in `README.md`. When adding the first implementation, document its entry point, directory layout, and prerequisites there.

## Local Development and Checks

Run these commands from the repository root. The project has no build scripts, application entry point, or automated test suite yet.

- `git status --short` lists modified and untracked files.
- `git diff` shows unstaged edits to tracked files.
- `git diff --cached` shows the exact changes staged for commit, including newly added files.
- `git diff --cached --check` flags whitespace errors and leftover conflict markers in staged changes.

When introducing a build or test tool, add the commands to install dependencies, run locally, and execute tests to `README.md`. Verify them from a clean checkout.

## Style and Naming

Use Markdown headings in logical order, with one top-level title per document. Put commands, paths, and filenames in backticks. Use fenced code blocks for multiline examples and label them with the relevant language. No formatter, linter, or language-specific indentation standard is configured.

## Testing Guidelines

Preview changed Markdown and follow any new instructions from the repository root. Check that relative links resolve and example commands produce the stated results. When adding executable code, include tests for expected behavior and likely failure cases. Document the chosen test framework and file naming convention alongside the test command.

## Commits and Pull Requests

The only commit, `first commit`, establishes no recurring message convention. Use a short imperative subject that names the change, such as `Document local setup in README`.

In each pull request, explain the change, why it is useful, and how you verified it. Link related issues when available. Include a rendered preview if formatting is central to the change.
