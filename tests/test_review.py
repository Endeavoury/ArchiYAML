from copy import deepcopy

from archiyaml import load, validate
from archiyaml.review import compare, decisions


def test_diff_and_decisions():
    old = load("docs/demo/orders.yaml")
    new = deepcopy(old)
    new["views"].reverse()
    assert compare(old, new) == []
    new["elements"][3]["name"] = "Parcel tracking"
    assert [c["change"] for c in compare(old, new)] == ["rename"]
    new["relationships"][2]["target"] = "delivery"
    assert compare(old, new)[1]["change"] == "endpoint"
    new["relationships"].pop(2)
    new["views"][1]["edges"] = []
    assert [c["change"] for c in compare(old, new)] == [
        "rename",
        "removed",
        "membership",
    ]
    new["model"]["properties"] = {
        "archiyaml.decisions": [
            {
                "id": "adr1",
                "status": "accepted",
                "url": "https://example.org/1",
                "title": "Tracking",
                "refs": ["tracking", "supports"],
            }
        ]
    }
    assert decisions(new, "tracking")[0]["id"] == "adr1"
    assert "missing decision reference supports" in validate(new)["errors"][0]
    new["model"]["properties"]["archiyaml.decisions"][0]["refs"].pop()
    assert not validate(new)["errors"]
