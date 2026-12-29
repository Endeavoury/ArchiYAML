# ArchiYAML command reference

Run `archiyaml --help` for the command list and `archiyaml COMMAND --help` for positional arguments, defaults and valid choices. Run `archiyaml --version` to check your installation. With no arguments, `archiyaml` opens the terminal overview in an interactive session.

Most model commands default to `architecture.yaml` in the current directory. An explicit path overrides the active context and configured default. The options below omit the common `-h` and `--help`. Short forms include `ls` for `list`, `rm` for `delete`, `obj` for `object` and `rel` for `relation`.

See the [terminal walkthrough](cli.md), [project scanner](scanner.md), [Git review guide](governance.md#git-review) and [shared workspace guide](workspace.md) for examples.

## Start a project

| Command | Purpose | Options |
| --- | --- | --- |
| `chat` | [Draft a model with an AI assistant](chat.md) or configure a provider with `chat setup` | `--file` `-o/--output` |
| `scan` | Infer application structure or generate a dependency inventory | `-o/--output` `--packages` `--local-only` `--dry-run` |
| `init` | Create an empty project or select a starter with `--template` | `--template` |
| `scaffold` | Create a sample project with views | — |
| `wizard` | Choose a template, project title and owner | `--file` |
| `templates` | Browse validated starters | — |
| `template` | Customize a catalog example. Use `--output` for YAML or omit it for JSON. | `--name` `--title` `--owner` `--system` `--lifecycle` `--source` `--target` `--output` |
| `types` | List available object and relationship kinds | — |
| `describe` | Describe a kind or a resource and its connections | `--file` `--format/-o` |

### Chat setup and model selection

| Where to run it | Command | Effect |
| --- | --- | --- |
| Terminal | `archiyaml chat` | Start a conversation. On first use, choose a provider and model. |
| Terminal | `archiyaml chat setup` | List models using your provider key and save a new default. |
| Terminal | `archiyaml chat --file orders/architecture.yaml -o revision` | Confirm before sharing the existing model. Use `/save` to write the draft to a new directory named `revision`. |
| Chat prompt | `/model` | Refresh the model list and switch for the current conversation only. |

The [model picker](chat.md#switch-models-during-a-conversation) is available from 2.7.1. Enter a number, an exact ID or part of a name. See [API keys and endpoints](chat.md#api-keys-and-endpoints) for provider configuration.

## Browse and trace dependencies

| Command | Purpose | Options |
| --- | --- | --- |
| `ui` | Browse and edit records in a full-screen terminal | `--file` |
| `explore` | Browse objects and follow relationships in the terminal | `--file` |
| `list` | Show IDs, kinds, titles and relationship endpoints | `--kind` `--group` `--owner` `--source` `--target` `--unused` `--format/-o` `--file` |
| `get` | Show one object, relation or view | `--file` `--format/-o` |
| `search` | Find records by text, type or metadata | `--file` `--kind` `--group` `--owner` `--source` `--target` `--unused` `--format/-o` `--fuzzy` |
| `neighbors` | List directly connected records | `--file` `--format/-o` |
| `tree` | Explore incoming and outgoing links | `--file` `--depth` `--limit` `--direction` `--json` |
| `dependencies` | Follow upstream dependencies | `--file` `--depth` `--limit` `--direction` `--json` |
| `path` | Find a shortest relationship path | `--file` `--depth` `--limit` `--direction` `--json` |
| `impact` | Trace paths between model records | `--target` `--kind` `--depth` `--limit` `--direction` |
| `explain` | Explain a record and its connections | `--file` |
| `cycles` | Find directed cycle groups | `--file` `--policy` `--format` |

## Edit records and views

| Command | Purpose | Options |
| --- | --- | --- |
| `add` | Create an object, relationship or view | `--dry-run` `--strict` `--kind/--type` `--title/--name` `--direction` `--objects` `--description` `--owner` `--lifecycle` `--system` `--source` `--target` `--label` `--access-mode` `--strength` `--directed/--no-directed` `--view` `--file` |
| `edit` | Open YAML in vi, or update record fields with flags | `--dry-run` `--strict` `--kind/--type` `--title/--name` `--direction` `--description` `--owner` `--lifecycle` `--system` `--source` `--target` `--label` `--access-mode` `--strength` `--directed/--no-directed` `--view` `--file` |
| `delete` | Remove an object, relationship or view | `--dry-run` `--strict` `--cascade` `--file` |
| `rename` | Change a stable ID and update references | `--file` `--dry-run` `--strict` |
| `clone` | Copy a record under a new ID | `--file` `--dry-run` `--strict` |
| `move` | Change an object's group within the catalog rules | `--file` `--dry-run` `--strict` `--group` `--kind` |
| `set` | Set a metadata field or properties.KEY | `--file` `--dry-run` `--strict` `--json-value` |
| `unset` | Remove a metadata field or property | `--file` `--dry-run` `--strict` |
| `label` | Attach a KEY=VALUE metadata label | `--file` `--dry-run` `--strict` |
| `tag` | Attach a metadata tag | `--file` `--dry-run` `--strict` |
| `bulk` | Set a field across multiple objects | `--file` `--dry-run` `--strict` `--field` `--value` |
| `format` | Normalize YAML while retaining comments | `--file` `--dry-run` `--strict` |
| `view` | Print the selected view and its contents as JSON | `--strict` `--with-context` `--json` |
| `view-action` | Edit view membership or layout and preview the result with `view ID add/remove/layout/preview` | `--file` `--dry-run` `--strict` `--direction` |

## Check model quality

| Command | Purpose | Options |
| --- | --- | --- |
| `validate` | Check YAML, IDs, relationships and views | `--strict` `--fix` `--policy` `--json` |
| `lint` | Fail on unresolved quality findings | `--file` `--json` `--fix` |
| `stats` | Show model counts and view coverage | `--file` `--json` |
| `doctor` | Report model quality and missing metadata | `--file` `--json` |
| `duplicates` | Find matching kinds and titles | `--file` `--json` |
| `orphans` | Find disconnected objects | `--file` `--json` |
| `score` | Score five quality dimensions | `--file` `--policy` `--format` |
| `audit` | Check governance and structural risks | `--file` `--policy` `--format` |
| `report` | Export an architecture quality report | `--file` `--policy` `--format` |
| `policy` | Check a governance policy | `--file` `--policy` `--format` |

## Review and restore changes

| Command | Purpose | Options |
| --- | --- | --- |
| `diff` | Compare YAML files, local edit history or a Git revision | `--json` |
| `changes` | Summarize semantic changes since a Git revision | `--file` `--since` `--format` |
| `blame` | Show Git line authors for a record | `--file` |
| `git` | Install a non-overwriting staged model validation hook | `--file` |
| `history` | List reversible YAML changes | `--file` |
| `undo` | Undo the last YAML change | `--file` |
| `redo` | Reapply the last undone change | `--file` |
| `snapshot` | Create, list or restore named copies of the model | `--file` |

## Render and exchange models

| Command | Purpose | Options |
| --- | --- | --- |
| `diagram` | Generate a filtered Mermaid diagram or JSON subgraph | `--file` `--layer` `--viewpoint` `--focus` `--depth` `--format` `--direction` |
| `export` | Print the complete model as JSON | `--strict` `--with-context` `--json` |
| `export-xml` | Export YAML to ArchiMate XML | — |
| `import-xml` | Import ArchiMate XML into YAML | — |
| `serve` | Serve the selected project on localhost | `--file` `--port` `--view` `--browser` |
| `open` | Serve and open a project in your browser | `--file` `--port` `--view` `--browser` |
| `watch` | Reload the browser on changes or use `--validate` for continuous checks | `--file` `--port` `--view` `--browser` `--validate` `--strict` |

## Work with shared models

| Command | Purpose | Options |
| --- | --- | --- |
| `db-init` | Create a SQLite workspace from YAML | — |
| `db-history` | Show workspace revisions | — |
| `db-export` | Write a workspace revision to YAML | `--revision` |
| `db-restore` | Restore a workspace revision | `--expected` |
| `editor` | Start the local SQLite workspace editor over MCP stdio | — |
| `discover-aws` | Compare a model with EC2 inventory | `--inventory` `--output` |

## Configure and upgrade

| Command | Purpose | Options |
| --- | --- | --- |
| `config` | Configure editor, theme and default-file | — |
| `context` | Switch between named model paths | — |
| `completion` | Generate shell completion code | — |
| `lsp` | Run the YAML language server over standard input/output | — |
| `migrate` | Migrate legacy resource namespaces | `--file` `--dry-run` `--strict` |
| `upgrade` | Upgrade project YAML to the current namespace | `--file` `--dry-run` `--strict` |
