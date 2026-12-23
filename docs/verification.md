# Release verification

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
uv pip install --python "$work/release/bin/python" "$work/dist/archiyaml-$(python tools/release.py)-py3-none-any.whl[test]"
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
