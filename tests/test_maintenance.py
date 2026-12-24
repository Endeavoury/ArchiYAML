import json

import pytest

from archiyaml import load, validate
from archiyaml.cli import main
from archiyaml.insights import structure
from archiyaml.maintenance import BLUEPRINTS


@pytest.mark.parametrize("name", BLUEPRINTS)
def test_templates(tmp_path, name):
    f = tmp_path / "architecture.yaml"
    assert main(["init", str(f), "--template", name]) == 0
    model = load(f)
    assert not validate(model, strict=True)["errors"]
    required = {
        "microservices": "billing",
        "enterprise": "underwriting",
        "aws": "storage",
        "azure": "record",
        "kubernetes": "ingress",
    }
    assert required[name] in {item["id"] for item in model["elements"]}
    assert len(model["views"]) == 3
    assert main(["init", str(f), "--template", name]) == 1


def test_project_edits(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("XDG_STATE_HOME", str(tmp_path))
    manifest = tmp_path / "architecture.yaml"
    assert main(["init", str(manifest), "--template", "aws"]) == 0
    for p in tmp_path.rglob("*.yaml"):
        p.write_text(p.read_text().replace("archiyaml/v1", "archyaml/v1"))
    file = ["--file", str(manifest)]
    assert main(["migrate", "--dry-run", *file]) == 0
    assert "archyaml/v1" in manifest.read_text()
    assert main(["migrate", *file]) == 0
    before = load(manifest)
    bulk = [
        "bulk",
        "edit",
        "runtime",
        "component",
        "--field",
        "owner",
        "--value",
        "Sam",
        *file,
    ]
    assert main([*bulk[:3], "missing", *bulk[3:]]) == 1
    assert load(manifest) == before
    assert main(bulk) == 0
    assert (
        sum(
            e.get("metadata", {}).get("owner") == "Sam"
            for e in load(manifest)["elements"]
        )
        == 2
    )
    assert main(["undo", *file]) == 0
    assert load(manifest) == before
    assert main(["format", *file]) == 0
    assert load(manifest) == before
    capsys.readouterr()
    assert main(["search", "componet", "--fuzzy", "--format", "json", *file]) == 0
    assert "component" in [x["id"] for x in json.loads(capsys.readouterr().out)]


def test_cycle_and_cut():
    model = {
        "elements": [],
        "relationships": [
            {"source": a, "target": b, "type": "Flow"}
            for a, b in [("a", "b"), ("b", "a"), ("b", "c")]
        ],
    }
    assert structure(model) == {
        "cycles": [["a", "b"]],
        "potentialSinglePointsOfFailure": ["b"],
    }


def test_diagram(capsys):
    file = ["--file", "tests/fixtures/orders.yaml"]
    assert main(["diagram", "--focus", "tracking", *file]) == 0
    assert "-->|Serving|" in capsys.readouterr().out
    assert main(["diagram", "--layer", "application", "--format", "json", *file]) == 0
    graph = json.loads(capsys.readouterr().out)
    assert len(graph["elements"]) == 1 and not graph["relationships"]
    assert main(["diagram", "--viewpoint", "unknown", *file]) == 1


def test_migration_preserves_free_text_and_rejects_collisions():
    from archiyaml.maintenance import migrate_record

    item = {
        "apiVersion": "archyaml/v1",
        "metadata": {
            "annotations": {
                "archyaml.io/kind-ref": "archyaml://catalog/archimate/3.2/Node"
            },
            "description": "Previous archyaml/v1 project",
        },
    }
    assert migrate_record(item) == 3
    assert (
        item["metadata"]["annotations"]["archiyaml.io/kind-ref"]
        == "archiyaml://catalog/archimate/3.2/Node"
    )
    assert item["metadata"]["description"] == "Previous archyaml/v1 project"
    assert migrate_record(item) == 0
    with pytest.raises(ValueError):
        migrate_record({"archyaml.decisions": [], "archiyaml.decisions": []})
