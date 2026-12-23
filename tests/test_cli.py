import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def cli(*args):
    return subprocess.run(
        ["archiyaml", *args], check=False, capture_output=True, text=True
    )


def test_cli(tmp_path):
    p = tmp_path / "new.yaml"
    assert cli("init", p).returncode == 0
    assert p.read_bytes() == Path("src/contract/base.yaml").read_bytes()
    p.write_text("keep")
    assert cli("init", p).returncode != 0
    assert p.read_text() == "keep"
    assert json.loads(cli("types").stdout)["version"] == "3.2"
    source = "tests/fixtures/orders.yaml"
    assert cli("validate", source, "--strict").returncode == 0
    assert (
        cli("export", source, "--json").stdout
        == Path("tests/fixtures/orders.json").read_text()
    )
    assert (
        json.loads(cli("view", source, "overview", "--json").stdout)["view"]["id"]
        == "overview"
    )
    bad = cli("view", source, "nope")
    assert bad.returncode and not bad.stdout and "nope" in bad.stderr
    shutil.copytree("tests/fixtures/orders-elements", tmp_path / "orders-elements")
    p.write_text(Path(source).read_text().replace("Serving", "Realization"))
    assert cli("validate", p, "--strict").returncode
    result = cli("export", p)
    assert "unchecked" in result.stderr and json.loads(result.stdout)
    p.write_text("bad: 1\nbad: 2")
    result = cli("validate", p)
    assert result.returncode and "duplicate" in result.stderr and not result.stdout


def test_drift(tmp_path):
    shutil.copytree(
        "tests/fixtures/orders-elements", tmp_path / "tests/fixtures/orders-elements"
    )
    for name in (
        "src/contract/catalog.yaml",
        "src/contract/base.yaml",
        "tests/fixtures/orders.yaml",
    ):
        target = tmp_path / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(name, target)
    subprocess.run(
        [sys.executable, ROOT / "tools/generate.py"],
        cwd=tmp_path,
        check=True,
        env={**os.environ, "PYTHONPATH": str(ROOT / "src/backend")},
    )
    generated = [
        "src/contract/*.schema.json",
        "src/contract/kinds.json",
        "src/contract/templates/**/*.yaml",
        "docs/reference.md",
        "tests/fixtures/relationships.yaml",
        "tests/fixtures/relationship-elements/*.yaml",
        "tests/fixtures/orders.json",
        "tests/fixtures/overview.json",
    ]

    def files(root):
        return {
            p.relative_to(root): p.read_bytes()
            for pattern in generated
            for p in root.glob(pattern)
        }

    assert files(tmp_path) == files(ROOT)
    assert len(list(tmp_path.glob("src/contract/templates/**/*.yaml"))) == 73


def test_selective_loading(tmp_path):
    project = tmp_path / "model.yaml"
    shutil.copy("tests/fixtures/enterprise.yaml", project)
    directory = tmp_path / "enterprise-elements"
    shutil.copytree("tests/fixtures/enterprise-elements", directory)
    (directory / "host.yaml").write_text("bad: [")
    result = cli("view", project, "outcomes", "--strict")
    assert result.returncode == 0, result.stderr
    assert [n["id"] for n in json.loads(result.stdout)["elements"]] == [
        "speed",
        "dispatch",
        "fulfill",
        "tracking",
    ]
    for args in [
        ("view", project, "rollout"),
        ("validate", project),
        ("export", project),
    ]:
        result = cli(*args)
        assert result.returncode and "host.yaml" in result.stderr and not result.stdout


def test_template_command(tmp_path):
    import yaml

    project = tmp_path / "model.yaml"
    assert cli("init", project).returncode == 0
    data = yaml.safe_load(project.read_text())
    for name, kind in [
        ("tracking", "ApplicationService"),
        ("fulfill", "BusinessProcess"),
    ]:
        file = tmp_path / "elements" / f"{name}.yaml"
        args = [
            "template",
            kind,
            "--name",
            name,
            "--owner",
            "shipping",
            "--lifecycle",
            "pilot",
            "--output",
            file,
        ]
        result = cli(*args)
        assert not result.returncode and not result.stdout, result.stderr
        original = file.read_text()
        assert cli(*args).returncode != 0
        assert file.read_text() == original
    link = cli(
        "template",
        "Serving",
        "--name",
        "supports",
        "--source",
        "tracking",
        "--target",
        "fulfill",
    )
    assert link.returncode == 0, link.stderr
    data["spec"]["relationships"] = json.loads(link.stdout)
    data["spec"]["views"] = [
        {
            "apiVersion": "archiyaml/v1",
            "kind": "View",
            "metadata": {"name": "support", "title": "Support"},
            "spec": {
                "nodes": ["fulfill.yaml", "tracking.yaml"],
                "edges": [{"ref": "supports"}],
            },
        }
    ]
    project.write_text(yaml.safe_dump(data))
    result = cli("view", project, "support", "--strict")
    assert not result.returncode, result.stderr
    assert json.loads(result.stdout)["elements"][0]["metadata"]["owner"] == "shipping"
    assert cli("validate", project, "--strict").returncode == 0
    assert cli("template", "Unknown").returncode != 0
    assert cli("template", "Goal", "--source", "x").returncode != 0
    wrong = tmp_path / "wrong.yaml"
    assert cli("template", "Goal", "--output", wrong).returncode != 0
    assert not wrong.exists()


def test_kind_cli():
    result = cli("describe", "ApplicationService")
    assert result.returncode == 0
    definition = json.loads(result.stdout)
    assert definition["category"] == "element"
    assert cli("describe", definition["uri"]).stdout == result.stdout
    bad = cli("describe", "MissingKind")
    assert bad.returncode != 0 and not bad.stdout and "MissingKind" in bad.stderr
    for args, sample in [
        (("export", "tests/fixtures/orders.yaml"), "orders"),
        (("view", "tests/fixtures/orders.yaml", "overview"), "overview"),
    ]:
        result = cli(*args, "--with-context", "--strict")
        assert result.returncode == 0, result.stderr
        bundle = json.loads(result.stdout)
        assert bundle["data"] == json.loads(
            Path(f"tests/fixtures/{sample}.json").read_text()
        )
        assert bundle["kinds"]["ApplicationService"] == definition


def test_starters_and_diagnostics(tmp_path):
    for kind in ("service", "layered"):
        folder = tmp_path / kind
        assert cli("scaffold", kind, folder).returncode == 0
        assert cli("scaffold", kind, folder).returncode == 1
        project = folder / "architecture.yaml"
        assert json.loads(cli("validate", project, "--json", "--strict").stdout) == []
        (folder / "elements/tracking.yaml").unlink()
        error = json.loads(cli("validate", project, "--json").stdout)[0]
        assert error["code"] == "invalid_view" and error["id"] == "services"
        assert "tracking.yaml" in error["message"]


def test_policy_diagnostics_and_xml(tmp_path):
    source = "docs/demo/orders.yaml"
    policy = tmp_path / "policy.yaml"
    policy.write_text("apiVersion: archiyaml/v1\nkind: Policy\nspec: {rules: []}\n")
    bad = cli("validate", source, "--policy", policy, "--json")
    assert bad.returncode == 1 and json.loads(bad.stdout)[0]["code"] == "invalid_policy"
    policy.write_text(
        "apiVersion: archiyaml/v1\nkind: Policy\nspec:\n  rules:\n    - {id: owner, appliesTo: ApplicationService, required: [owner], severity: warning}\n"
    )
    warning = cli("validate", source, "--policy", policy, "--json")
    assert warning.returncode == 0
    assert json.loads(warning.stdout)[0]["id"] == "tracking"
    xml = tmp_path / "orders.xml"
    assert cli("export-xml", source, xml).returncode == 0
    assert cli("export-xml", source, xml).returncode == 1
    assert cli("import-xml", xml, tmp_path / "copy").returncode == 0
    assert (
        json.loads(
            cli("diff", source, tmp_path / "copy/architecture.yaml", "--json").stdout
        )
        == []
    )
