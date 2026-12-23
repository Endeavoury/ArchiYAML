from pathlib import Path

import archiyaml as arch

ROOT = Path(__file__).resolve().parent
PROJECT = ROOT / "intelligence.yaml"


def test_single_project_and_complete_views():
    project = PROJECT
    model = arch.load(project)
    assert arch.validate(model, strict=True) == {"errors": [], "warnings": []}
    assert (
        arch.export_json(model) == (ROOT / "exports" / "intelligence.json").read_text()
    )
    assert (
        arch.export_json(arch.resolve_view(model, "overview"))
        == (ROOT / "exports" / "overview.json").read_text()
    )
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
    model = arch.load(PROJECT)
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
    } == agencies | {"community"}
    for agency in agencies:
        assert (agency, "Assignment", agency + "-role") in edges
        assert (agency + "-role", "Realization", "cap-" + agency) in edges


def test_architecture_levels():
    model = arch.load(PROJECT)
    views = arch.list_views(model)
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
    data = arch.load(PROJECT)
    assert (
        arch.get_element(data, "fbi")["name"] == "Federal Bureau of Investigation (FBI)"
    )
    for actor in arch.resolve_view(data, "agencies")["elements"]:
        name = actor["name"]
        assert " / " not in name and len(name.split()) >= 2
        assert "fullName" not in actor.get("properties", {})
        assert not actor["description"].startswith(name.split(" (")[0] + ".")


def test_foundry_responsibilities_and_data_access():
    model = arch.load(PROJECT)
    view = arch.resolve_view(model, "foundry-functions")
    kinds = {e["id"]: e["type"] for e in view["elements"]}
    assert kinds["foundry"] == "ApplicationComponent"
    edges = {(r["source"], r["type"], r["target"]) for r in view["relationships"]}
    for app, business, owner in [
        ("group-reports", "evidence-quality", "role-process"),
        ("link-claims", "assessment-management", "role-analyze"),
        ("flag-gaps", "independent-review", "reviewer"),
    ]:
        assert kinds[app] == "ApplicationFunction"
        assert kinds[business] == "BusinessFunction"
        assert ("foundry", "Assignment", app) in edges
        assert (app, "Serving", business) in edges
        assert (owner, "Assignment", business) in edges

    records = arch.resolve_view(model, "foundry-records")
    assert {
        (r["source"], r["target"], r["accessMode"])
        for r in records["relationships"]
        if r["source"] in kinds
    } == {
        ("group-reports", "data-process", "readWrite"),
        ("link-claims", "data-process", "read"),
        ("link-claims", "data-analyze", "readWrite"),
        ("flag-gaps", "data-analyze", "read"),
    }


def test_disciplines_and_nato_readings():
    model = arch.load(PROJECT)
    disciplines = arch.resolve_view(model, "disciplines")
    assert {
        edge["source"]
        for edge in disciplines["relationships"]
        if edge["type"] == "Serving" and edge["target"] == "cap-collect"
    } == {"humint", "osint", "imint", "geoint", "masint", "sigint"}

    doctrine = arch.resolve_view(model, "nato-doctrine")
    assert {
        (edge["source"], edge["target"])
        for edge in doctrine["relationships"]
        if edge["type"] == "Association"
    } == {
        ("ajp-2", "record-analyze"),
        ("ajp-2-1", "record-plan"),
        ("ajp-2-7", "record-collect"),
        ("ajp-3-26", "record-disseminate"),
    }


def test_intelligence_software_supports_exercise_tasks():
    view = arch.resolve_view(arch.load(PROJECT), "intelligence-tools")
    edges = {(r["source"], r["type"], r["target"]) for r in view["relationships"]}
    for tool, task, responsibility in [
        ("analysts-notebook", "chart-sources", "evidence-quality"),
        ("socet-gxp", "annotate-berth", "evidence-quality"),
        ("arcgis", "map-berth", "assessment-management"),
        ("tableau", "compare-rates", "assessment-management"),
        ("intellipedia", "record-dissent", "independent-review"),
    ]:
        component = arch.get_element(view, tool)
        assert component["type"] == "ApplicationComponent"
        assert component["metadata"]["links"][0]["url"].startswith("https://")
        assert (tool, "Assignment", task) in edges
        assert (task, "Serving", responsibility) in edges


def test_public_sources_and_exercise_disclaimer():
    model = arch.load(PROJECT)
    assert "open-source information" in model["model"]["properties"]["disclaimer"]
    for element in model["elements"]:
        links = element.get("metadata", {}).get("links", [])
        assert links, element["id"]
        assert all(link["title"] and link["url"].startswith("https://") for link in links)


def test_every_diagram_and_the_full_example_are_connected():
    model = arch.load(PROJECT)
    edges = {r["id"]: (r["source"], r["target"]) for r in model["relationships"]}

    def check_connected(name, nodes, refs):
        neighbors = {node: set() for node in nodes}
        for ref in refs:
            source, target = edges[ref]
            neighbors[source].add(target)
            neighbors[target].add(source)
        pending = [next(iter(nodes))]
        seen = set()
        while pending:
            node = pending.pop()
            if node not in seen:
                seen.add(node)
                pending.extend(neighbors[node] - seen)
        assert seen == nodes, (name, nodes - seen)

    check_connected("model", {e["id"] for e in model["elements"]}, edges)
    for view in model["views"]:
        check_connected(
            view["id"],
            {n["ref"] for n in view["nodes"]},
            [r["ref"] for r in view["edges"]],
        )
        boxes = [n["bounds"] for n in view["nodes"] if "bounds" in n]
        assert len({(b["x"], b["y"]) for b in boxes}) == len(boxes), view["id"]


def test_technology_services_and_storage_support_the_same_records():
    model = arch.load(PROJECT)

    def edges(view):
        return {
            (r["source"], r["type"], r["target"])
            for r in arch.resolve_view(model, view)["relationships"]
        }

    infrastructure = edges("infrastructure")
    storage = edges("storage")
    for step, node, software, function, service, artifact in [
        (
            "process", "evidence-node", "ceph-gateway", "store-observations",
            "observation-storage", "observation-file",
        ),
        (
            "analyze", "assessment-node", "postgresql", "persist-judgments",
            "judgment-storage", "judgment-table",
        ),
        (
            "disseminate", "edition-node", "opensearch", "index-editions",
            "edition-search", "edition-index",
        ),
    ]:
        assert ("site", "Aggregation", node) in infrastructure & storage
        assert (node, "Aggregation", software) in infrastructure
        assert (software, "Assignment", function) in infrastructure
        assert (function, "Realization", service) in infrastructure
        assert (service, "Serving", "app-" + step) in infrastructure
        assert (node, "Assignment", artifact) in storage
        assert (artifact, "Realization", "data-" + step) in storage
        assert ("function-" + step, "Access", "data-" + step) in storage


def test_every_element_has_another_view():
    model = arch.load(PROJECT)
    appearances = {element["id"]: set() for element in model["elements"]}
    for view in model["views"]:
        for node in view["nodes"]:
            appearances[node["ref"]].add(view["id"])
    assert not [key for key, views in appearances.items() if len(views) < 2]


def test_recommended_archimate_views():
    expected = {
        "enterprise": {
            "Business strategy": "Strategy",
            "Business capability map": "Capability Map",
            "Enterprise value streams": "Value Stream",
            "Strategic objectives": "Goal Realization",
            "Enterprise landscape": "Layered",
            "Transformation roadmap": "Implementation and Migration",
        },
        "domain": {
            "Domain capability map": "Capability Map",
            "Domain business processes": "Business Process Cooperation",
            "Domain application landscape": "Application Cooperation",
            "Domain information model": "Information Structure",
            "Domain services": "Service Realization",
            "Domain target architecture": "Layered",
        },
        "solution": {
            "Solution context": "Layered",
            "Requirements traceability": "Requirement Realization",
            "Business-to-application mapping": "Application Usage",
            "Application integration": "Application Cooperation",
            "Solution data model": "Information Structure",
            "Infrastructure dependencies": "Technology Usage",
            "Solution migration": "Migration",
        },
        "system": {
            "Internal component architecture": "Application Structure",
            "System interfaces": "Application Cooperation",
            "System data structure": "Information Structure",
            "Infrastructure architecture": "Technology",
            "Deployment architecture": "Implementation and Deployment",
            "Technical service dependencies": "Technology Usage",
        },
    }
    model = arch.load(PROJECT)
    views = {v["name"]: v for v in model["views"]}
    diagrams = set()
    for level, recommendations in expected.items():
        for name, viewpoint in recommendations.items():
            view = views[name]
            assert view["metadata"]["labels"]["architecture"] == level
            assert view["viewpoint"] == viewpoint
            edges = frozenset(edge["ref"] for edge in view["edges"])
            assert edges and edges not in diagrams, name
            diagrams.add(edges)
