# Release verification

Verify a release from a clean checkout. Use these checks to compare generated files, test the CLI and inspect packaged artifacts.

Run these Bash commands from the repository root with Python 3.14 and network access. The temporary directory keeps both environments and the CLI outputs outside the checkout. The online audit is separate from the offline test suite.

```bash
set -e
work=$(mktemp -d)
python -m venv "$work/dev"
source "$work/dev/bin/activate"
python -m pip install -q -e '.[test]' build uv
PYTHONPATH=src/backend python tools/generate.py
python tools/verify_rules.py
ruff check src tools tests
ruff format --check src tools tests
python -m pytest -q
python -m build --wheel --outdir "$work/dist"
uv venv --python 3.11 "$work/release"
wheel=("$work"/dist/archiyaml-*.whl)
uv pip install --python "$work/release/bin/python" "${wheel[0]}[test]"
source "$work/release/bin/activate"
python -m pytest -q
mkdir "$work/tests"
cp -r tests/fixtures "$work/tests/"
cp docs/getting-started.md "$work/"
cd "$work"
mkdir copy
cp -r tests/fixtures/orders-elements copy/
cp -n tests/fixtures/orders.yaml copy/first.yaml
archiyaml validate copy/first.yaml --strict
archiyaml view copy/first.yaml overview --json > first.json
archiyaml init my-model.yaml
archiyaml template BusinessProcess --name fulfill --title "Fulfill order" --output elements/fulfill.yaml
archiyaml template ApplicationService --name tracking --title "Order tracking" --owner order-platform --lifecycle pilot --output elements/tracking.yaml
archiyaml types > types.json
python - <<'PY'
from pathlib import Path
p = Path("my-model.yaml")
snippet = Path("getting-started.md").read_text().split("```yaml\n")[1].split("```")[0]
p.write_text(snippet)
PY
archiyaml validate my-model.yaml --strict
archiyaml export my-model.yaml --json > my-model.json
archiyaml view my-model.yaml services --json > services.json
archiyaml validate tests/fixtures/orders.yaml
archiyaml validate tests/fixtures/orders.yaml --strict
archiyaml export tests/fixtures/orders.yaml --json > orders.json
archiyaml view tests/fixtures/orders.yaml overview --json > overview.json
cmp orders.json tests/fixtures/orders.json
cmp overview.json tests/fixtures/overview.json
cmp first.json overview.json
```

The two test runs include a check for generated file drift. To detect stale files in a checkout before regenerating, run pytest immediately after installation as well.

## 1.0 release evidence

The 1.0.0 candidate passed the [tag workflow](https://github.com/Endeavoury/ArchiYAML/actions/runs/51149557958). A local upgrade rehearsal used the checksum-verified 0.5.0 wheel to create a multi-file project. The 1.0 candidate validated it and exported the same JSON. After a SQLite round trip, 0.5.0 read the exported YAML and reproduced the original JSON.

Both large examples and the order, enterprise and relationships fixtures passed XML schema validation against the 3.1 diagram XSD and preserved the normalized model on reimport. The following measurements are local observations on Python 3.14 and Node 26. They are useful for regression checks on the same host.

| Example | Elements | Links | Views | Strict validation | Traversal | Viewer test load |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Google | 265 | 465 | 84 | 223 ms | 0.63 ms | 372 ms |
| Intelligence | 204 | 333 | 70 | 180 ms | 0.65 ms | 177 ms |

Validation and traversal are medians of three calls on a loaded model. Traversal used the first element, both directions, five hops and the default result limit. Viewer time measures one jsdom mount of the compiled viewer with the exported model and a simulated fetch. It excludes network latency and browser painting.

The viewer tests exercise layout saves, quality navigation, AI citations and export handling. Image decoding and canvas drawing use test doubles. Chat uses a simulated Ollama response, discovery uses an EC2 inventory fixture, and assistant tests use the shared skill scripts. Live provider and visual checks remain separate.
