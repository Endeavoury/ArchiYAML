import json
from pathlib import Path

import pytest
import yaml

import archyaml
from archyaml.io import load
from archyaml.kinds import build_index


def test_catalog_index():
    index = load("src/contract/kinds.json")
    assert len(index) == 75
    assert len({item["uri"] for item in index.values()}) == 75
    for name, item in index.items():
        assert (
            archyaml.describe_kind(name) == archyaml.describe_kind(item["uri"]) == item
        )
        assert item["contrastDefinition"] == index[item["contrast"]]["definition"]
        assert item["question"].endswith("?")
        if name in {"Architecture", "View"}:
            assert item["language"] == "ArchiYAML" and "source" not in item
        else:
            assert item["source"]["document"] == "N221"
            assert 2 <= item["source"]["page"] <= 13
    assert index["Equipment"]["group"] == "physical"
    assert index["Equipment"]["layer"] == "technology"
    assert index["ApplicationService"]["source"]["page"] == 8
    assert index["ApplicationService"]["contrast"] == "ApplicationInterface"
    assert index["Serving"]["sourceRole"] == "provider"
    assert index["Serving"]["targetRole"] == "consumer"
    assert index["Association"]["direction"] == "undirected-unless-directed"
    assert index["Access"]["attributes"]["accessMode"]["example"] == "readWrite"
    for name in ("OrJunction", "AndJunction"):
        assert index[name]["sameRelationshipType"]
        assert index[name]["source"]["entry"] == "Junction"


def test_references_and_schemas():
    schemas = {
        name: load(f"src/contract/{name}.schema.json")
        for name in ("element", "relationship")
    }
    for path in Path("src/contract/templates").glob("*/*.yaml"):
        data = load(path)
        if isinstance(data, list):
            (record,) = data
            schema = schemas["relationship"]["items"]
        else:
            record = data
            schema = schemas["element"]["then"]
        ref = record["metadata"]["annotations"]["archyaml.io/kind-ref"]
        info = archyaml.describe_kind(ref)
        assert info["kind"] == record["kind"] == path.stem
        assert info["definition"] == record["metadata"]["description"]
        options = schema["properties"]["kind"]["oneOf"]
        choice = next(option for option in options if option["const"] == path.stem)
        assert choice["x-archyaml-kind"] == ref
        assert info["definition"] in choice["description"]


def test_invalid_context(tmp_path):
    catalog = archyaml.list_types()
    catalog["semantics"]["Device"]["contrast"] = "Unknown"
    with pytest.raises(ValueError, match="Device"):
        build_index(catalog)
    record = load("src/contract/templates/technology/Device.yaml")
    record["metadata"]["annotations"]["archyaml.io/kind-ref"] = (
        "archyaml://catalog/archimate/3.2/Node"
    )
    path = tmp_path / "device.yaml"
    path.write_text(yaml.safe_dump(record))
    with pytest.raises(ValueError, match="kind-ref"):
        archyaml.load(path)
    with pytest.raises(ValueError):
        archyaml.describe_kind("https://example.org/Device")


def test_view_context():
    data = archyaml.load("tests/fixtures/enterprise.yaml")
    view = archyaml.resolve_view(data, "outcomes")
    before = archyaml.export_json(view)
    bundle = archyaml.with_kind_context(view)
    assert set(bundle["kinds"]) == {
        "Architecture",
        "View",
        "Goal",
        "Capability",
        "BusinessProcess",
        "ApplicationService",
        "Realization",
        "Serving",
    }
    assert json.loads(before) == bundle["data"] == view
    bundle["kinds"]["Goal"]["source"]["page"] = 0
    assert archyaml.describe_kind("Goal")["source"]["page"] == 3


def test_kind_guides_match_templates():
    root = Path("docs/kinds")
    contents = (root / "README.md").read_text(encoding="utf-8")
    reference = Path("docs/reference.md").read_text(encoding="utf-8")
    templates = {p.stem: p for p in Path("src/contract/templates").glob("*/*.yaml")}
    assert {p.parent.name for p in root.glob("*/README.md")} == set(templates)
    assert reference.count("\n#### Example\n") == len(templates)
    for kind, template in templates.items():
        page = root / kind / "README.md"
        text = page.read_text(encoding="utf-8")
        assert text.count("\n## Example\n") == 1
        example = text.split("\n## Example\n")[1].split("\n## ")[0]
        snippet = f"```yaml\n{template.read_text(encoding='utf-8')}```"
        assert snippet in example
        assert f"({kind}/README.md#example)" in contents
        assert f"(kinds/{kind}/README.md)" in reference
        assert archyaml.describe_kind(kind)["definition"] in text
        assert f"../../../{template.as_posix()}" in text
