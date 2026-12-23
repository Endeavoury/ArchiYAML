import subprocess
import sys
from pathlib import Path

from archiyaml import load, resolve_view, validate
from archiyaml.io import dump
from archiyaml.io import load as raw

SKILL = Path(".agents/skills/archiyaml")


def run(folder, content, *args):
    return subprocess.run(
        [sys.executable, SKILL / "scripts/create.py", folder, *args],
        input=content,
        check=False,
        capture_output=True,
        text=True,
    )


def test_skill_discovery():
    for name in ("archiyaml", "archiyaml-context"):
        source = Path("src/skill") / name / "SKILL.md"
        for client in (".agents", ".claude"):
            assert (Path(client) / "skills" / name / "SKILL.md").samefile(source)


def test_shared_skill_example(tmp_path):
    instructions = (SKILL / "SKILL.md").read_text()
    assert Path(".claude/skills/archiyaml/SKILL.md").read_text() == instructions
    example = instructions.split("<<'MODEL'\n")[1].split("\nMODEL")[0]
    folder = tmp_path / "models/orders"
    result = run(folder, example, "--strict")
    assert result.returncode == 0, result.stderr
    manifest = folder / "architecture.yaml"
    assert load(manifest) == load("tests/fixtures/orders.json")
    assert raw(manifest)["spec"]["views"][0]["spec"]["nodes"] == [
        "fulfill.yaml",
        "tracking.yaml",
    ]
    element = folder / "elements/tracking.yaml"
    element.write_text("existing work")
    assert run(folder, example).returncode != 0
    assert element.read_text() == "existing work"


def test_skill_round_trip(tmp_path):
    name = "enterprise"
    original = load("tests/fixtures/enterprise.yaml")
    folder = tmp_path / name
    result = run(folder, dump(original))
    assert result.returncode == 0, result.stderr
    saved = load(folder / "architecture.yaml")
    assert not validate(saved)["errors"]
    assert sorted(saved["elements"], key=lambda e: e["id"]) == sorted(
        original["elements"], key=lambda e: e["id"]
    )
    assert len(list((folder / "elements").glob("*.yaml"))) == len(original["elements"])
    for view in original["views"]:
        assert resolve_view(saved, view["id"]) == resolve_view(original, view["id"])


def test_invalid_plan_leaves_no_project(tmp_path):
    folder = tmp_path / "invalid"
    model = load("tests/fixtures/orders.json")
    model["relationships"][0]["target"] = "missing"
    result = run(folder, dump(model))
    assert result.returncode and "missing" in result.stderr
    assert not folder.exists()
    model["relationships"][0].update(source="fulfill", target="tracking")
    result = run(folder, dump(model), "--strict")
    assert result.returncode and "unchecked" in result.stderr
    assert not folder.exists()
    result = run(folder, dump(model))
    assert result.returncode == 0 and "unchecked" in result.stderr
