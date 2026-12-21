# Release verification

Run these Bash commands from the repository root with Python 3.14 and network access. The temporary directory keeps both environments and the CLI outputs outside the checkout. The online audit is separate from the offline test suite.

```bash
set -e
work=$(mktemp -d)
python -m venv "$work/dev"
source "$work/dev/bin/activate"
python -m pip install -q -e '.[test]' build uv
PYTHONPATH=src python tools/generate.py
python tools/verify_rules.py
ruff check src tools tests
ruff format --check src tools tests
python -m pytest -q
python -m build --wheel --outdir "$work/dist"
uv venv --python 3.11 "$work/release"
uv pip install --python "$work/release/bin/python" "$work/dist/archyaml-0.1.0-py3-none-any.whl[test]"
source "$work/release/bin/activate"
python -m pytest -q
cp -r examples README.md "$work"
cd "$work"
mkdir copy
cp -r examples/elements copy/
cp -n examples/intelligence.yaml copy/first.yaml
archyaml validate copy/first.yaml --strict
archyaml view copy/first.yaml overview --json > first.json
archyaml init my-model.yaml
archyaml template BusinessProcess --name disseminate --title "Brief the decision desk" --output elements/disseminate.yaml
archyaml template ApplicationService --name briefing-service --title "Briefing delivery" --owner exercise-team --lifecycle pilot --output elements/briefing-service.yaml
archyaml types > types.json
python - <<'PY'
from pathlib import Path
p = Path("my-model.yaml")
snippet = Path("README.md").read_text().split("```yaml\n")[1].split("```")[0]
p.write_text(snippet)
PY
archyaml validate my-model.yaml --strict
archyaml export my-model.yaml --json > my-model.json
archyaml view my-model.yaml services --json > services.json
archyaml validate examples/intelligence.yaml
archyaml validate examples/intelligence.yaml --strict
archyaml export examples/intelligence.yaml --json > intelligence.json
archyaml view examples/intelligence.yaml overview --json > overview.json
cmp intelligence.json examples/intelligence.json
cmp overview.json examples/overview.json
cmp first.json overview.json
```

The two test runs include a check for generated file drift. To detect stale files in a checkout before regenerating, run pytest immediately after installation as well.
