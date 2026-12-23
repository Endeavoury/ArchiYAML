import pytest

from archiyaml import load
from archiyaml.exchange import export_xml, import_xml
from archiyaml.quality import quality


@pytest.mark.parametrize(
    "file",
    [
        "docs/demo/orders.yaml",
        "tests/fixtures/enterprise.yaml",
        "tests/fixtures/relationships.yaml",
    ],
)
def test_exchange(file):
    model = load(file)
    assert import_xml(export_xml(model)) == model


def test_external_xml():
    data = b"""<model xmlns="http://www.opengroup.org/xsd/archimate/3.0/" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" identifier="sample">
      <name>Shop</name><elements><element identifier="app" xsi:type="ApplicationComponent"><name>Cart</name></element></elements>
    </model>"""
    model = import_xml(data)
    assert model["elements"][0]["id"] == "app"
    assert import_xml(export_xml(model)) == model
    for invalid in [
        b"<!DOCTYPE test>" + data,
        data.replace(b"</model>", b"<organizations/></model>"),
        b"<bad>",
    ]:
        with pytest.raises(ValueError):
            import_xml(invalid)


def test_policy():
    model = load("docs/demo/orders.yaml")
    rule = {
        "id": "own",
        "severity": "error",
        "appliesTo": "ApplicationService",
        "required": ["owner"],
    }
    policy = {"apiVersion": "archiyaml/v1", "kind": "Policy", "spec": {"rules": [rule]}}
    report = quality(model, [], policy)
    assert report["violations"] == [
        {"id": "tracking", "field": "owner", "severity": "error", "rule": "own"}
    ]
    assert len(report["missingOwner"]) == 5
    rule["severity"] = "unknown"
    with pytest.raises(ValueError):
        quality(model, [], policy)
