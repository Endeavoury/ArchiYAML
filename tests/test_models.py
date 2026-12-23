import json
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator

import archiyaml as api


@pytest.fixture
def model():
    return api.load("tests/fixtures/orders.yaml")


def errors(data, strict=False):
    return api.validate(data, strict, file="source.yaml")["errors"]


def test_examples(model):
    for path in [
        Path("src/contract/base.yaml"),
        *Path("tests/fixtures").glob("*.yaml"),
    ]:
        assert not errors(api.load(path), True)
    exported = api.export_json(model)
    assert exported == Path("tests/fixtures/orders.json").read_text()
    assert api.export_json(json.loads(exported)) == exported
    assert api.get_neighbors(model, "tracking") == [
        {"ref": "fulfill", "relationship": "supports"}
    ]
    assert api.get_element(model, "tracking")["type"] == "ApplicationService"
    with pytest.raises(KeyError):
        api.resolve_view(model, "absent")


def test_reuse():
    data = api.load("tests/fixtures/enterprise.yaml")
    api.validate(data)
    next(n for n in data["elements"] if n["id"] == "tracking")["name"] = "Renamed"
    before = api.export_json(data)
    for view in api.list_views(data):
        result = api.resolve_view(data, view["id"])
        assert [n["id"] for n in result["elements"]] == [
            r["ref"] for r in result["view"]["nodes"]
        ]
        assert api.get_element(result, "tracking")["name"] == "Renamed"
        result["elements"].clear()
        result["view"]["nodes"].clear()
    assert before == api.export_json(data)
    assert not errors(data, True)


@pytest.mark.parametrize(
    "source",
    [
        "a: [",
        "a: 1\na: 2",
        "nested: {x: 1, x: 2}",
        "!!python/object:os.system {}",
        "a: .inf",
        "a: .nan",
        "a: 2020-01-01",
        "1: test",
        "x: &x [*x]",
        "!!binary Zm9v",
        "a: !!set {a: null}",
    ],
)
def test_yaml(tmp_path, source):
    path = tmp_path / "invalid.yaml"
    path.write_text(source)
    with pytest.raises(ValueError, match="invalid.yaml"):
        api.load(path)


@pytest.mark.parametrize(
    "section,fields",
    [
        ("model", {"id": "supports"}),
        ("model", {"name": "  "}),
        ("model", {"id": "A-b"}),
        ("model", {"id": "a\n"}),
        ("model", {"properties": {"time": float("nan")}}),
        ("model", {"unknown": True}),
        ("elements", {"id": "tracking"}),
        ("elements", {"group": "physical"}),
        ("elements", {"name": " "}),
        ("elements", {"type": "Task"}),
        ("elements", {"style": {}}),
        ("views", {"direction": "up"}),
        ("views", {"id": "fulfill"}),
        ("views", {"name": ""}),
        ("views", {"nodes": [{"ref": "tracking"}]}),
        ("views", {"edges": [{"ref": "fulfill"}]}),
        ("views", {"edges": [{"ref": "supports"}] * 2}),
        ("views", {"nodes": [{"ref": "tracking"}] * 2 + [{"ref": "fulfill"}]}),
        ("views", {"nodes": [{"ref": "supports"}]}),
        ("views", {"edges": [{"ref": "supports", "bendpoints": [{"x": 0}]}]}),
        ("relationships", {"source": "gone"}),
        ("relationships", {"target": "supports"}),
        ("relationships", {"accessMode": "read"}),
        ("relationships", {"strength": "+"}),
        ("relationships", {"directed": True}),
        ("relationships", {"label": "data"}),
        ("relationships", {"type": "Access", "accessMode": "foo"}),
        ("relationships", {"type": "Flow", "label": " "}),
        ("relationships", {"type": "Influence", "strength": "bad"}),
        ("relationships", {"type": "Association", "directed": 1}),
    ],
)
def test_bad_fields(model, section, fields):
    item = model[section] if section == "model" else model[section][0]
    item.update(fields)
    assert errors(model)


def test_versions(model):
    assert errors(dict(model, archimate=3.2))
    assert errors(dict(model, format="architecture/v2"))
    assert errors(dict(model, extra=1))


def test_diagnostic(model):
    model["relationships"][0]["target"] = "missing"
    message = errors(model)[0]
    assert all(
        x in message
        for x in [
            "source.yaml",
            "$.relationships[0].target",
            "supports",
            "missing",
            "Replace",
        ]
    )


def test_registry():
    c = api.list_types()
    Draft202012Validator(api.load("src/contract/catalog.schema.json")).validate(c)
    counts = {}
    for section in ("elements", "connectors", "relationships"):
        types = [k for items in c[section].values() for k in items]
        counts[section] = len(set(types))
        assert len(types) == counts[section]
    assert counts == {"elements": 60, "connectors": 2, "relationships": 11}
    assert set(c["connectors"]["connector"]) == {"AndJunction", "OrJunction"}
    rows = api.load("src/contract/rules.yaml")["rows"]
    assert len({tuple(row[:3]) for row in rows}) == len(rows)


@pytest.mark.parametrize(
    "path",
    sorted(Path("src/contract/templates").glob("*/*.yaml")),
    ids=lambda p: p.stem,
)
def test_snippet(model, path):
    item = api.load(path)
    if isinstance(item, list):
        (item,) = item
    assert item["type"] == path.stem
    if "source" in item:
        model = api.load("tests/fixtures/relationships.yaml")
        model["relationships"] = [item]
    elif item["group"] == "connector":
        model["elements"].append(item)
        model["relationships"][0]["target"] = item["id"]
        model["relationships"].append(
            {
                "id": "second",
                "source": item["id"],
                "target": "fulfill",
                "type": "Serving",
            }
        )
        model["views"] = []
        assert not errors(model, True)
        return
    else:
        model["elements"].append(item)
    assert not errors(model, True)


def test_junction(model):
    model["views"] = []
    model["elements"].append({"id": "join", "type": "OrJunction", "group": "connector"})
    model["relationships"][0]["target"] = "join"
    assert errors(model)
    model["relationships"].append(
        {"id": "next", "type": "Flow", "source": "join", "target": "fulfill"}
    )
    assert errors(model)
    model["relationships"][1]["type"] = "Serving"
    assert not errors(model)


def test_association(model):
    model["elements"].append(
        {"id": "role", "name": "Owner", "type": "BusinessRole", "group": "business"}
    )
    model["relationships"].append(
        {"id": "a", "source": "role", "target": "supports", "type": "Association"}
    )
    view = model["views"][0]
    view["nodes"].append({"ref": "role"})
    view["edges"].insert(0, {"ref": "a"})
    assert not errors(model, True)
    view["edges"].pop()
    assert errors(model)
    model["relationships"][1]["source"] = "a"
    model["views"] = []
    assert errors(model)


def test_rules(model):
    model["relationships"][0]["type"] = "Flow"
    assert not errors(model, True)
    model["relationships"][0]["type"] = "Realization"
    assert not errors(model)
    assert "unchecked" in api.validate(model)["warnings"][0]
    assert "unchecked" in errors(model, True)[0]
    data = api.load("tests/fixtures/relationships.yaml")
    next(r for r in data["relationships"] if r["type"] == "Access").update(
        type="Serving"
    )
    for r in data["relationships"]:
        r.pop("accessMode", None)
    assert "forbidden" in errors(data)[0]


def test_resolved_schema(model):
    from referencing import Registry, Resource

    schema = api.load("src/contract/resolved.schema.json")
    schema["$id"] = "https://example.org/resolved.schema.json"
    registry = Registry().with_resource(
        "https://example.org/model.schema.json",
        Resource.from_contents(api.load("src/contract/model.schema.json")),
    )
    result = api.resolve_view(model, "overview")
    Draft202012Validator(schema, registry=registry).validate(result)
    assert result == api.load("tests/fixtures/overview.json")


def test_extensions(model):
    for item in [
        model["model"],
        model["elements"][0],
        model["relationships"][0],
        model["views"][0],
    ]:
        item.update(
            description="Notes",
            properties={"custom": [None, True, 4, {"more": "value"}]},
        )
    assert not errors(model, True)


def test_type_diagnostic(model):
    model["relationships"][0]["directed"] = True
    assert "Remove directed from Serving" in errors(model)[0]


def test_size(model):
    model["views"][0]["nodes"][0]["bounds"] = {"x": 0, "y": 1, "width": 0, "height": 3}
    assert errors(model)
