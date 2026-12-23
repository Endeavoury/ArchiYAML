"""Offline kind descriptions derived from the vocabulary used for validation."""

import re
from copy import deepcopy
from functools import cache

from .io import DATA, load


def kind_uri(kind, version):
    return f"archiyaml://catalog/archimate/{version}/{kind}"


def build_index(catalog):
    """Expand the registry once and check references between kind descriptions."""
    version = catalog["version"]
    index = {}
    semantics = catalog["semantics"]
    for family, category in (
        ("elements", "element"),
        ("connectors", "connector"),
        ("relationships", "relationship"),
    ):
        for group, entries in catalog[family].items():
            for kind, (_, *values) in entries.items():
                if kind in index or kind not in semantics:
                    raise ValueError(f"{kind}: provide exactly one kind description")
                info = semantics[kind].copy()
                page = info.pop("page")
                item = {
                    "kind": kind,
                    "uri": kind_uri(kind, version),
                    "label": re.sub(r"(?<!^)([A-Z])", r" \1", kind),
                    "category": category,
                    "group": group,
                    "language": "ArchiMate",
                    "version": version,
                    "source": {
                        "publisher": "The Open Group",
                        "document": "N221",
                        "page": page,
                    },
                    **info,
                }
                if category == "relationship":
                    src, dst, *attrs = values
                    item["example"] = {
                        field: {
                            "kind": catalog["endpoints"][key][0],
                            "title": catalog["endpoints"][key][1],
                        }
                        for field, key in (("source", src), ("target", dst))
                    }
                    item["attributes"] = {a: catalog["attributes"][a] for a in attrs}
                    item["direction"] = (
                        "undirected-unless-directed"
                        if kind == "Association"
                        else "source-to-target"
                    )
                    if not {"sourceRole", "targetRole"} <= item.keys():
                        raise ValueError(f"{kind}: describe both endpoint roles")
                else:
                    item["example"] = values[0]
                    if category == "connector":
                        item["source"]["entry"] = "Junction"
                        item["sameRelationshipType"] = True
                    elif group not in ("motivation", "composite"):
                        item["layer"] = "technology" if group == "physical" else group
                index[kind] = item
    if semantics.keys() != index.keys():
        raise ValueError("Remove unknown kinds from catalog.semantics")
    for kind, info in catalog["resources"].items():
        index[kind] = {
            "kind": kind,
            "label": kind,
            "category": "resource",
            "language": "ArchiYAML",
            "version": "v1",
            "uri": f"archiyaml://catalog/archiyaml/v1/{kind}",
            **info,
        }
    for kind, item in index.items():
        other = item["contrast"]
        if other not in index or other == kind:
            raise ValueError(f"{kind}: choose a different registered contrast kind")
        item["contrastDefinition"] = index[other]["definition"]
    return index


@cache
def _index():
    return build_index(load(DATA / "catalog.yaml"))


def describe_kind(kind):
    """Resolve a kind name or exact catalog URI without fetching remote data."""
    try:
        entry = _index()[kind.rsplit("/", 1)[-1]]
        if kind not in (entry["kind"], entry["uri"]):
            raise KeyError(kind)
        return deepcopy(entry)
    except KeyError:
        raise ValueError(
            f"Unknown kind {kind!r}. Choose a kind from archiyaml types"
        ) from None


def with_kind_context(data):
    """Wrap a normalized model or resolved view with one entry per used kind."""
    names = {"Architecture"}
    if "view" in data or data.get("views"):
        names.add("View")
    for section in ("elements", "relationships"):
        names.update(item["type"] for item in data[section])
    return {
        "data": data,
        "kinds": {name: describe_kind(name) for name in sorted(names)},
    }
