import json
from pathlib import Path

import pytest
import yaml

import archiyaml as api
from archiyaml.io import load as read_yaml


def test_resource_round_trip():
    data = api.load("tests/fixtures/enterprise.yaml")
    assert not api.validate(data, strict=True)["errors"]
    view = api.resolve_view(json.loads(api.export_json(data)), "outcomes")
    assert view["model"]["metadata"]["labels"]["domain"] == "logistics"
    assert view["view"]["metadata"]["owner"] == "portfolio-office"
    item = api.get_element(view, "tracking")
    assert item["type"] == "ApplicationService"
    assert item["metadata"]["lifecycle"] == "pilot"
    assert item["metadata"]["annotations"]["example.org/service-id"] == "svc-042"
    assert item["metadata"]["links"][0]["title"] == "Tracking runbook"
    assert item["properties"]["latencyP95Ms"] == 250
    edge = next(r for r in view["relationships"] if r["id"] == "supports")
    assert edge["metadata"]["labels"] == {"criticality": "high"}
    assert edge["source"] == "tracking"


@pytest.mark.parametrize(
    "section,key,bad",
    [
        (None, "apiVersion", "archiyaml/v3"),
        (None, "kind", "Unknown"),
        (None, "status", {}),
        ("metadata", "name", "bad/name"),
        ("metadata", "title", " "),
        ("metadata", "tags", ["same", "same"]),
        ("metadata", "links", [{"title": "Local file", "url": "file:///tmp/x"}]),
        ("metadata", "labels", {"billing": False}),
        ("metadata", "annotations", {"revision": 3}),
        ("spec", "group", "business"),
        ("spec", "owner", " "),
        ("spec", "lifecycle", 3),
        ("spec", "unexpected", "invalid"),
        ("spec", "properties", ["one"]),
    ],
)
def test_bad_element(tmp_path, section, key, bad):
    record = read_yaml("src/contract/templates/application/ApplicationService.yaml")
    target = record if section is None else record[section]
    target[key] = bad
    path = tmp_path / "tracking.yaml"
    path.write_text(yaml.safe_dump(record))
    with pytest.raises(ValueError, match=r"tracking.yaml: \$"):
        api.load(path)


def test_wrong_attribute(tmp_path):
    record = read_yaml("src/contract/templates/dependency/Serving.yaml")
    record[0]["spec"]["accessMode"] = "read"
    path = tmp_path / "edge.yaml"
    path.write_text(yaml.safe_dump(record))
    with pytest.raises(ValueError, match="spec"):
        api.load(path)


def test_catalog_completeness():
    catalog = api.list_types()
    snippets = list(Path("src/contract/templates").glob("*/*.yaml"))
    assert {p.stem for p in snippets} == catalog["templates"]["properties"].keys()
    assert {p.parent.name for p in snippets} == catalog["templates"]["owners"].keys()
    for path in snippets:
        data = read_yaml(path)
        doc = data[0] if isinstance(data, list) else data
        assert doc["apiVersion"] == "archiyaml/v1"
        assert doc["kind"] == path.stem
        assert doc["metadata"]["tags"]
        assert (
            doc["spec"]["properties"] == catalog["templates"]["properties"][path.stem]
        )
