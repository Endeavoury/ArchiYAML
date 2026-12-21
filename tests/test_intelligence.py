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
    agencies = {
        "odni",
        "cia",
        "dia",
        "nsa",
        "nga",
        "nro",
        "army",
        "navy",
        "marines",
        "air-force",
        "space-force",
        "doe",
        "dhs",
        "uscg",
        "fbi",
        "dea",
        "inr",
        "treasury",
    }
    assert {
        e["id"] for e in arch.resolve_view(model, "agencies")["elements"]
    } == agencies
    for agency in agencies:
        assert (agency, "Assignment", agency + "-role") in edges
        assert (agency + "-role", "Realization", "cap-" + agency) in edges


def test_architecture_levels(monkeypatch):
    monkeypatch.setitem(app.config, "MODELS", Path("examples"))
    model = arch.load("examples/intelligence.yaml")
    views = arch.list_views(model)
    assert (
        app.test_client().get("/api/projects/intelligence.yaml/views").json["data"]
        == views
    )
    levels = ["enterprise", "domain", "solution", "system"]
    assert list(dict.fromkeys(v["architecture"] for v in views)) == levels
    for level in levels:
        assert any(v["id"] == level and v["architecture"] == level for v in views)
        assert arch.resolve_view(model, level)["relationships"]
    for key in ["fbi", "nsa", "cia", "inr", "doe", "space-force"]:
        assert any(
            v["architecture"] == "domain"
            and any(
                e["id"] == key for e in arch.resolve_view(model, v["id"])["elements"]
            )
            for v in views
        )


def test_agency_display_names():
    data = arch.load("examples/intelligence.yaml")
    assert (
        arch.get_element(data, "fbi")["name"] == "Federal Bureau of Investigation (FBI)"
    )
    for actor in arch.resolve_view(data, "agencies")["elements"]:
        name = actor["name"]
        assert " / " not in name and len(name.split()) >= 2
        assert "fullName" not in actor.get("properties", {})
        assert not actor["description"].startswith(name.split(" (")[0] + ".")
