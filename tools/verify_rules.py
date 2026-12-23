"""Optional online audit against the pinned Archi 3.2 data."""

import xml.etree.ElementTree as ET
from urllib.request import urlopen

from archiyaml import list_types, load


def verify():
    table = load("src/contract/rules.yaml")
    url = (
        table["source"]
        .replace("github.com", "raw.githubusercontent.com")
        .replace("/tree/", "/")
    )

    def read(name):
        with urlopen(f"{url}/{name}.xml", timeout=20) as response:
            return ET.fromstring(response.read())

    matrix = read("relationships")
    keys = {
        key.get("relationship").removesuffix("Relationship"): key.get("char")
        for key in read("relationships-keys")
    }
    c = list_types()
    assert matrix.get("version") == table["archimate"] == c["version"]
    assert {row.get("concept") for row in matrix} == {
        k for g in c["elements"].values() for k in g
    } | {"Relationship", "Junction"}
    assert keys.keys() == {k for g in c["relationships"].values() for k in g}
    for s, r, t, decision, cell in table["rows"]:
        entry = matrix.find(f"source[@concept='{s}']/target[@concept='{t}']")
        assert entry.get("relations") == cell, (s, r, t)
        assert decision == ("allow" if keys[r] in cell else "deny"), (s, r, t)
    print(f"Verified vocabulary and {len(table['rows'])} rows against {url}")


if __name__ == "__main__":
    verify()
