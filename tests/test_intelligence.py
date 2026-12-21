from pathlib import Path

import archyaml as arch
from api.server import app


def test_single_project_and_complete_views(monkeypatch):
    root = Path("examples")
    monkeypatch.setitem(app.config, "MODELS", root)
    client = app.test_client()
    assert client.get("/api/projects").json == ["intelligence.yaml"]
    project = root / "intelligence.yaml"
    model = arch.load(project)
    assert arch.validate(model, strict=True) == {"errors": [], "warnings": []}
    assert client.get("/api/projects/intelligence.yaml").json["data"] == model
    assert {r["type"] for r in model["relationships"]} == {
        kind for group in arch.list_types()["relationships"].values() for kind in group
    }
    for section, refs in [("elements", "nodes"), ("relationships", "edges")]:
        assert {item["id"] for item in model[section]} == {
            item["ref"] for view in model["views"] for item in view[refs]
        }
    for view in model["views"]:
        selected = arch.load(project, view=view["id"])
        assert not arch.validate(selected, strict=True, partial=True)["errors"]
        assert arch.resolve_view(selected, view["id"]) == arch.resolve_view(
            model, view["id"]
        )


def test_cycle_and_capabilities():
    model = arch.load("examples/intelligence.yaml")
    stages = ["plan", "collect", "process", "analyze", "disseminate", "evaluate"]
    edges = {(r["source"], r["type"], r["target"]) for r in model["relationships"]}
    for index, step in enumerate(stages):
        stage = "stage-" + step
        assert ("mission", "Composition", stage) in edges
        assert (
            stage,
            "Triggering",
            "stage-" + stages[(index + 1) % len(stages)],
        ) in edges
        assert ("cap-" + step, "Serving", stage) in edges
        assert (step, "Realization", "cap-" + step) in edges
        assert ("role-" + step, "Assignment", step) in edges
    for agency in ["fbi", "nsa", "cia", "odni", "inr", "dia", "nga"]:
        assert (agency, "Assignment", agency + "-role") in edges
        assert (agency + "-role", "Realization", "cap-" + agency) in edges
