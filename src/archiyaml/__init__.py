"""Queries take a validated model. Lists preserve document order."""

from copy import deepcopy
from typing import Protocol

from .io import DATA, dump
from .kinds import describe_kind, with_kind_context
from .project import load
from .validation import validate

__all__ = [
    "Renderer",
    "describe_kind",
    "export_json",
    "get_element",
    "get_neighbors",
    "list_types",
    "list_views",
    "load",
    "resolve_view",
    "validate",
    "with_kind_context",
]


def list_types():
    return load(DATA / "catalog.yaml")


def lookup(items, ident):
    for item in items:
        if item["id"] == ident:
            return deepcopy(item)
    raise KeyError(f"Unknown ID {ident}. Choose an existing ID")


def get_element(data, ident):
    return lookup(data["elements"], ident)


def get_neighbors(data, ident):
    lookup(data["elements"] + data["relationships"], ident)
    return [
        {
            "ref": r["target"] if ident == r["source"] else r["source"],
            "relationship": r["id"],
        }
        for r in data["relationships"]
        if ident in (r["source"], r["target"])
    ]


def list_views(data):
    result = []
    for view in data["views"]:
        item = {"id": view["id"], "name": view["name"]}
        level = view.get("metadata", {}).get("labels", {}).get("architecture")
        if level:
            item["architecture"] = level
        result.append(item)
    return result


def resolve_view(data, ident):
    view = lookup(data["views"], ident)

    def selected(section, refs):
        index = {item["id"]: item for item in data[section]}
        return [deepcopy(index[r["ref"]]) for r in view[refs]]

    return {
        "format": data["format"],
        "archimate": data["archimate"],
        "model": deepcopy(data["model"]),
        "view": view,
        "elements": selected("elements", "nodes"),
        "relationships": selected("relationships", "edges"),
    }


def export_json(data):
    return dump(data)


class Renderer(Protocol):
    def render(self, view: dict) -> bytes:
        """Accept resolve_view output and return the rendered document."""
        ...
