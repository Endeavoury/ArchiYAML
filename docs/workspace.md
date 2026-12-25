# Optional workspace features

The default configuration reads YAML files. For a live editing demo, import an independent copy into SQLite. A database holds one model and its revision history. The original YAML stays unchanged.

## Run locally

Use a source checkout with Python 3.11+, Node 22.22.3+ on a [supported line](compatibility.md) and Bash. From the repository root, run the following in a fresh environment.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install '.[api]'
npm ci --prefix src/frontend
npm run build --prefix src/frontend
mkdir -p models/live
archiyaml db-init models/live/team.db docs/demo/orders.yaml
export ARCHIYAML_DB="$PWD/models/live/team.db"
export ARCHIYAML_MODELS="$PWD/models/live"
read -rs -p "Choose a private edit token: " ARCHIYAML_EDIT_TOKEN
export ARCHIYAML_EDIT_TOKEN
python -m uvicorn --app-dir src/backend api.local:app --host 127.0.0.1 --port 8000
```

Open [the viewer](http://127.0.0.1:8000/viewer/) in two windows and select `workspace.yaml`. Choose an element, expand **Edit workspace**, enter the token and move the element. The viewer pins the displayed positions and saves the layout. Visible clients follow revision events and check every two seconds as a fallback. Close the editing panel to resume updates. A stale write returns HTTP 409. Reload before reapplying your move.

The virtual project reserves the filename `workspace.yaml`. All connected readers can see it, including HTTP MCP clients. Layout writes, record edits and activity history require an edit token. Keep the service on loopback or use authenticated private infrastructure with TLS. Unset both `ARCHIYAML_EDIT_TOKEN` and `ARCHIYAML_EDITORS` to disable browser writes. Keep the database on local storage and back it up. Each revision stores a full snapshot of up to 8 MiB.

## Review and undo

From another terminal with the environment activated, inspect the history and export to a fresh folder.

```bash
archiyaml db-history models/live/team.db
archiyaml db-export models/live/team.db models/review
archiyaml diff docs/demo/orders.yaml models/review/architecture.yaml
```

If the current revision is 2, run `archiyaml db-restore models/live/team.db 1 --expected 2` to append revision 3 with the initial model. Use `db-export` with `--revision 1` to export the initial snapshot. YAML formatting and comments are outside the stored model.

## Edit through MCP

The HTTP endpoint remains read-only. For a trusted local client with filesystem access, register a separate stdio process. Use absolute paths and configure your client to require approval for `apply_rename`.

```bash
codex mcp add archiyaml-editor -- "$PWD/.venv/bin/archiyaml" editor "$PWD/models/live/team.db"
claude mcp add --transport stdio archiyaml-editor -- "$PWD/.venv/bin/archiyaml" editor "$PWD/models/live/team.db"
```

Ask the editor to call `revisions`, then `preview_rename` for element `tracking` with title `Parcel tracking` and the current revision. Review the change before allowing `apply_rename` with identical arguments and `confirm: true`. The process accepts only its most recent preview. The confirmation field checks intent supplied by the client. Human approval depends on client settings. Check the history and use `db-restore` to undo.

## Ask about a view

To enable **Ask AI**, run Ollama locally with a model that supports JSON output and set `ARCHIYAML_OLLAMA_MODEL` to its installed name before starting the API. Open a named view and ask which process uses Order tracking. Each question sends the current view's IDs, names, types and relationship endpoints to `http://127.0.0.1:11434/api/chat` on the API host. The server limits context to 32,000 serialized characters and links only citations found in that view. Verify generated answers against the model. Questions are independent and the app keeps no chat history.

## Discover AWS EC2 instances

Use an existing inventory or omit `--inventory` to invoke the AWS CLI with the current profile and region. Live discovery requires permission to describe EC2 instances. Only run it in an account you are authorized to inspect.

```bash
archiyaml discover-aws docs/demo/orders.yaml --inventory docs/demo/ec2.json
archiyaml discover-aws docs/demo/orders.yaml --inventory docs/demo/ec2.json --output models/discovered
```

The first command previews changes. The second writes a new project with technology nodes. The importer matches `properties.aws.instanceId`, preserves existing names and updates state and instance type. It never deletes missing instances or modifies cloud resources. Review new nodes before adding them to views.

## Individual editors

To attribute changes, configure `ARCHIYAML_EDITORS` on the API process as a JSON object mapping editor names to distinct private bearer tokens. Generate independent random values, keep them out of source control and provide each person only their own token. Use a secret manager or a private shell. For example, before starting the server in Bash, enter a JSON object with the shape `{"Alex":"<first secret>","Sam":"<second secret>"}` at this prompt.

```bash
unset ARCHIYAML_EDIT_TOKEN
read -rs -p "Editor credentials as JSON " ARCHIYAML_EDITORS
export ARCHIYAML_EDITORS
```

Open **Edit workspace** on a selected element or relationship, enter the assigned token and save a title or description. Use **Recent activity** to check author and revision. With the panel closed, another session receives the new revision automatically. To adjust positions, enable **Move nodes** from **Diagram tools**. Edits save to SQLite. Use `db-export` to publish a reviewed revision back to a new YAML folder.

The single edit token remains supported as the shared identity. Each named editor has the same write permissions. Read endpoints are still accessible to any connected client. For remote use, provide authenticated access, HTTPS and a proxy that allows event streaming. If a save conflicts, copy the draft, reload the project and reconcile it with the latest revision.
