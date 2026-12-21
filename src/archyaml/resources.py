"""Translate resource documents to the stable model used by queries and exports."""

import re
from copy import deepcopy

API_VERSION = "archyaml/v1"
CATALOG_FIELDS = ("owner", "lifecycle", "system")


def unpack(resource):
    """Call after schema validation. Leave compact records unchanged."""
    if "apiVersion" not in resource:
        return resource
    kind = resource["kind"]
    metadata = resource["metadata"].copy()
    spec = resource["spec"].copy()
    item = {"id": metadata.pop("name")}
    if "title" in metadata:
        item["name"] = metadata.pop("title")
    if "description" in metadata:
        item["description"] = metadata.pop("description")
    for key in CATALOG_FIELDS:
        if key in spec:
            metadata[key] = spec.pop(key)
    if metadata:
        item["metadata"] = metadata
    if "properties" in spec:
        item["properties"] = spec.pop("properties")
    if kind == "Architecture":
        return {"format": "architecture/v2", "model": item, **spec}
    if kind != "View":
        item["type"] = kind
    return {**item, **spec}


def template(catalog, kind):
    """Build the same editable example for the CLI and the reference generator."""

    for family in ("elements", "connectors", "relationships"):
        for group, entries in catalog[family].items():
            if kind not in entries:
                continue
            purpose, *values = entries[kind]
            defaults = catalog["templates"]
            ident = re.sub(r"(?<!^)([A-Z])", r"-\1", kind).lower()
            spec = {}
            if family == "relationships":
                source, target, *attributes = values
                spec.update(source=source, target=target)
                for field in attributes:
                    spec[field] = catalog["attributes"][field]["example"]
                title = f"{catalog['endpoints'][source][1]} → {catalog['endpoints'][target][1]}"
                if kind == "Association" and not spec.get("directed"):
                    title = title.replace("→", "—")
            else:
                spec["group"] = group
                title = values[0]
            spec.update(
                owner=defaults["owners"][group],
                system=defaults["system"],
                lifecycle=defaults["lifecycle"],
                properties=deepcopy(defaults["properties"][kind]),
            )
            metadata = deepcopy(defaults["metadata"])
            metadata["tags"].append(group.replace("_", "-"))
            return {
                "apiVersion": API_VERSION,
                "kind": kind,
                "metadata": {
                    "name": ident,
                    "title": title,
                    "description": purpose + ".",
                    **metadata,
                },
                "spec": spec,
            }
    raise ValueError(f"Unknown kind {kind!r}. Choose a type from archyaml types")
