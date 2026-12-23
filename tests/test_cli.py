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


def test_cli_resource_namespace(tmp_path):
    project = tmp_path / "architecture.yaml"
    assert cli("init", project).returncode == 0
    assert project.read_text().startswith("apiVersion: archiyaml/v1\n")
    resource = json.loads(cli("template", "ApplicationService").stdout)
    assert resource["apiVersion"] == "archiyaml/v1"
    assert resource["metadata"]["annotations"]["archiyaml.io/kind-ref"] == (
        "archiyaml://catalog/archimate/3.2/ApplicationService"
    )
    assert cli("validate", project, "--strict").returncode == 0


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
        "docs/kinds/**/README.md",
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


def test_edit_project_records(tmp_path):
    path = tmp_path / "model.yaml"

    def run(*args):
        result = cli(*args)
        assert not result.returncode, result.stderr
        return result.stdout

    run("init", path)
    for ident, kind in (
        ("tracking", "ApplicationService"),
        ("fulfill", "BusinessProcess"),
    ):
        run("add", "object", path, ident, "--kind", kind)
    element = tmp_path / "elements/tracking.yaml"
    element.write_text("# Keep this comment\n" + element.read_text())
    run("edit", "element", path, "tracking", "--title", "Tracking", "--owner", "Orders")
    assert element.read_text().startswith("# Keep this comment")
    assert "tracking  ApplicationService  Tracking" in run("list", "object", path)
    run(
        "add",
        "relation",
        path,
        "supports",
        "--kind",
        "Serving",
        "--source",
        "tracking",
        "--target",
        "fulfill",
        "--strict",
    )
    run(
        "edit",
        "relationship",
        path,
        "supports",
        "--description",
        "Supports fulfillment",
    )
    assert "tracking -> fulfill" in run("list", "relation", path)
    model = json.loads(run("export", path, "--strict"))
    assert model["relationships"][0]["description"] == "Supports fulfillment"
    assert model["elements"][1]["metadata"]["owner"] == "Orders"
    run("delete", "relation", path, "supports")
    run("delete", "object", path, "tracking")
    assert not element.exists()
    assert not run("list", "relation", path)


def test_edit_views_and_protect_references(tmp_path):
    path = tmp_path / "orders.yaml"
    shutil.copy("tests/fixtures/orders.yaml", path)
    folder = tmp_path / "orders-elements"
    shutil.copytree("tests/fixtures/orders-elements", folder)
    original = path.read_bytes()
    tracking = (folder / "tracking.yaml").read_bytes()
    for args in (
        ("add", "object", path, "tracking", "--kind", "Node"),
        ("add", "object", path, "../invalid", "--kind", "Node"),
        ("add", "object", path, "extra", "--kind", "Serving"),
        ("add", "object", path, "extra", "--kind", "Node", "--view", "missing"),
        ("edit", "relation", path, "supports", "--source", "missing"),
        ("edit", "object", path, "missing", "--title", "New"),
        ("delete", "object", path, "tracking"),
        ("delete", "relation", path, "supports"),
    ):
        result = cli(*args)
        assert result.returncode == 1 and "Traceback" not in result.stderr
    dry = cli("delete", "object", path, "tracking", "--cascade", "--dry-run")
    assert not dry.returncode and "supports" in dry.stdout and "overview" in dry.stdout
    assert path.read_bytes() == original
    assert (folder / "tracking.yaml").read_bytes() == tracking
    assert not (folder / "extra.yaml").exists()
    assert not cli(
        "add",
        "object",
        path,
        "extra",
        "--kind",
        "ApplicationService",
        "--view",
        "overview",
    ).returncode
    assert not cli("edit", "relation", path, "supports", "--source", "extra").returncode
    assert not cli("delete", "object", path, "extra", "--cascade").returncode
    data = json.loads(cli("export", path, "--strict").stdout)
    assert not data["relationships"] and not data["views"][0]["edges"]
    assert not (folder / "extra.yaml").exists()
    assert (folder / "tracking.yaml").read_bytes() == tracking


def test_edit_inline_and_transitive_links(tmp_path):
    path = tmp_path / "inline.yaml"
    shutil.copy("src/contract/starter.yaml", path)
    assert not cli(
        "add",
        "relation",
        path,
        "related",
        "--kind",
        "Association",
        "--source",
        "reliable",
        "--target",
        "supports",
    ).returncode
    result = cli("delete", "object", path, "tracking", "--cascade")
    assert not result.returncode, result.stderr
    assert "related" in result.stdout and "supports" in result.stdout
    model = json.loads(cli("export", path, "--strict").stdout)
    assert "tracking" not in {e["id"] for e in model["elements"]}
    assert {r["id"] for r in model["relationships"]} == {"implements", "achieves"}


def test_edit_resource_views_and_quoted_values(tmp_path):
    path = tmp_path / "model.yaml"
    assert not cli("init", path).returncode
    path.write_text(
        path.read_text().replace(
            "views: []",
            """views:
  - apiVersion: archiyaml/v1
    kind: View
    metadata: {name: overview, title: Overview}
    spec: {direction: TB, nodes: [], edges: []}""",
        )
    )
    for ident, kind in (
        ("alerts", "ApplicationService"),
        ("fulfill", "BusinessProcess"),
    ):
        result = cli(
            "add",
            "object",
            path,
            ident,
            "--kind",
            kind,
            "--title",
            "Yes",
            "--view",
            "overview",
        )
        assert not result.returncode, result.stderr
    result = cli(
        "add",
        "relation",
        path,
        "serves",
        "--kind",
        "Serving",
        "--source",
        "alerts",
        "--target",
        "fulfill",
        "--view",
        "overview",
    )
    assert not result.returncode, result.stderr
    model = json.loads(cli("view", path, "overview", "--strict").stdout)
    assert model["elements"][0]["name"] == "Yes"
    assert model["relationships"][0]["id"] == "serves"
    assert not cli("delete", "object", path, "alerts", "--cascade").returncode
    assert not cli("validate", path, "--strict").returncode


def test_default_model_cli(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    assert "architecture.yaml" in cli("--help").stdout
    assert "archiyaml init" in cli("validate").stderr
    assert not cli("init").returncode
    path = tmp_path / "architecture.yaml"
    assert path.is_file()
    assert cli("init").returncode
    for ident, kind in (("app", "ApplicationService"), ("work", "BusinessProcess")):
        result = cli("add", "object", ident, "--kind", kind)
        assert not result.returncode, result.stderr
    assert not cli(
        "add",
        "relation",
        "supports",
        "--kind",
        "Serving",
        "--source",
        "app",
        "--target",
        "work",
    ).returncode
    assert not cli("edit", "object", "app", "--title", "Tracking").returncode
    assert "Tracking" in cli("list", "object").stdout
    assert "app -> work" in cli("list", "relation").stdout
    assert cli("export").stdout == cli("export", path, "--json").stdout
    assert json.loads(cli("validate", "--json").stdout) == []
    assert not cli("delete", "relation", "supports").returncode
    assert not cli("delete", "object", "work").returncode
    assert not cli("validate", "--strict").returncode


def test_optional_model_precedes_required_arguments():
    from archiyaml.cli import command_parser

    parser = command_parser()
    for command, args in (
        ("view", ["overview"]),
        ("impact", ["tracking"]),
        ("diff", ["new.yaml"]),
        ("export-xml", ["out.xml"]),
        ("discover-aws", []),
    ):
        default = parser.parse_args([command, *args])
        explicit = parser.parse_args([command, "architecture.yaml", *args])
        assert default == explicit
    assert parser.parse_args(["db-init", "test.db"]).file == Path("architecture.yaml")


def test_terminal_output(monkeypatch, capsys):
    from archiyaml import terminal

    monkeypatch.setattr(terminal, "interactive", lambda stream: True)
    monkeypatch.setenv("NO_COLOR", "1")
    monkeypatch.setenv("COLUMNS", "48")
    terminal.home()
    terminal.records(
        "architecture.yaml",
        [
            {
                "id": "supports",
                "type": "Serving",
                "source": "app",
                "target": "work",
                "name": "[blue]Label[/blue]",
            }
        ],
        True,
    )
    terminal.status("Would edit supports", ["architecture.yaml"], preview=True)
    terminal.diagnostic("Error", "Invalid model")
    out, err = capsys.readouterr()
    assert "ArchiYAML" in out and "app → work" in out
    assert "[blue]Label[/blue]" in out and "Would edit supports" in out
    assert "Invalid model" in err and "\x1b" not in out + err


def test_vi_edits_and_recovery(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("TMPDIR", str(tmp_path))
    monkeypatch.setenv("PATH", str(tmp_path) + os.pathsep + os.environ["PATH"])
    editor = tmp_path / "vi"
    editor.write_text(
        f"#!{sys.executable}\n"
        "import os, sys\n"
        "from pathlib import Path\n"
        "draft = Path(sys.argv[1])\n"
        "text = draft.read_text()\n"
        "assert draft.suffix == '.yaml'\n"
        "assert os.environ['OLD'] in text\n"
        "draft.write_text(text.replace(os.environ['OLD'], os.environ['NEW']))\n"
    )
    editor.chmod(0o700)

    def edit(old, new, *args):
        monkeypatch.setenv("OLD", old)
        monkeypatch.setenv("NEW", new)
        return cli("edit", *args)

    assert not cli("scaffold", "service", "demo").returncode
    path = tmp_path / "demo/architecture.yaml"
    result = edit("Order tracking", "Shipping", path)
    assert not result.returncode, result.stderr
    monkeypatch.chdir(path.parent)
    assert not edit("Shipping", "Orders").returncode
    assert not edit("Order tracking", "Tracking API", "object", "tracking").returncode
    result = edit(
        "source: tracking", "source: tracking\n  owner: team", "relation", "supports"
    )
    assert not result.returncode, result.stderr
    data = json.loads(cli("export", "--strict").stdout)
    assert data["model"]["name"] == "Orders"
    assert data["elements"][0]["name"] == "Tracking API"
    assert data["relationships"][0]["metadata"]["owner"] == "team"

    original = path.read_bytes()
    assert not edit("Orders", "Orders").returncode
    assert not edit("Orders", "Preview", "--dry-run").returncode
    for result in (
        edit("name: supports", "name: renamed", "relation", "supports"),
        edit("target: fulfill", "target: missing", "relation", "supports"),
        edit("Orders", "[invalid"),
    ):
        assert result.returncode == 1, result.stderr
        recovery = Path(result.stderr.split("Draft saved at ")[1].strip())
        assert recovery.is_file()
    assert path.read_bytes() == original
    editor.write_text("#!/bin/sh\nexit 1\n")
    assert cli("edit").returncode == 1
    assert path.read_bytes() == original
