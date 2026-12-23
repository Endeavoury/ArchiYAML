"""Regression tests for the Google portfolio and Lantern Books exercise."""

from collections import Counter
from pathlib import Path

import archiyaml as arch
import pytest

ROOT = Path(__file__).parent
PROJECT = ROOT / "google.yaml"


@pytest.fixture(scope="module")
def model():
    return arch.load(PROJECT)


def test_exports_and_sources(model):
    assert arch.validate(model, strict=True) == {"errors": [], "warnings": []}
    assert "fictional" in model["model"]["properties"]["disclaimer"]
    overview = arch.resolve_view(model, "overview")
    for name, data in [("google", model), ("overview", overview)]:
        assert arch.export_json(data) == (ROOT / "exports" / f"{name}.json").read_text()
    for element in model["elements"]:
        links = element.get("metadata", {}).get("links", [])
        assert links, element["id"]
        assert all(link["url"].startswith("https://") and link["title"] for link in links)


def test_diagrams_are_connected_and_complete(model):
    edges = {r["id"]: (r["source"], r["target"]) for r in model["relationships"]}
    appearances = Counter()
    drawn = set()
    for view in model["views"]:
        nodes = {n["ref"] for n in view["nodes"]}
        appearances.update(nodes)
        neighbors = {key: set() for key in nodes}
        for ref in view["edges"]:
            drawn.add(ref["ref"])
            a, b = edges[ref["ref"]]
            neighbors[a].add(b)
            neighbors[b].add(a)
        seen = set()
        pending = [next(iter(nodes))]
        while pending:
            key = pending.pop()
            if key not in seen:
                seen.add(key)
                pending.extend(neighbors[key] - seen)
        assert seen == nodes, view["id"]
    assert drawn == edges.keys()
    assert all(appearances[x["id"]] >= 2 for x in model["elements"])
    assert {r["type"] for r in model["relationships"]} == {
        t for group in arch.list_types()["relationships"].values() for t in group
    }


def test_architecture_levels_and_shared_viewpoints(model):
    levels = ["enterprise", "domain", "solution", "system"]
    assert list(dict.fromkeys(v["architecture"] for v in arch.list_views(model))) == levels
    # Keep both examples navigable through the same 25 recommended viewpoints.
    reference = arch.load(ROOT.parent / "intelligence" / "intelligence.yaml")
    views = {v["id"]: v for v in model["views"]}
    common = 0
    for other in reference["views"]:
        if other["id"] in levels + ["overview"] or other["id"] not in views:
            continue
        view = views[other["id"]]
        assert view["viewpoint"] == other["viewpoint"]
        assert view["metadata"]["labels"]["architecture"] == other["metadata"]["labels"]["architecture"]
        common += 1
    assert common >= 25


def test_replay_and_measurement_boundaries(model):
    retry = arch.resolve_view(model, "retry")
    access = {
        (r["target"], r["accessMode"]) for r in retry["relationships"]
        if r["source"] == "suppress" and r["type"] == "Access"
    }
    assert access == {
        ("data-pubsub", "read"), ("data-sql", "read"), ("notice-log", "readWrite")
    }
    flows = {
        (r["source"], r["target"]) for r in model["relationships"]
        if r["type"] == "Flow"
    }
    assert {("tags", "analytics"), ("sql", "bigquery"), ("analytics", "bigquery")} <= flows
    assert ("gmail", "analytics") not in flows
    assert ("sql", "analytics") not in flows


def test_view_loading(model):
    for view in model["views"]:
        name = view["id"]
        selected = arch.load(PROJECT, view=name)
        assert not arch.validate(selected, partial=True, strict=True)["errors"]
        assert arch.resolve_view(selected, name) == arch.resolve_view(model, name)
