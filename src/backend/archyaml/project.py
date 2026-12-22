"""Expand file-based projects into the self-contained v1 interchange format."""

from functools import cache
from pathlib import Path

from jsonschema import Draft202012Validator

from .io import DATA
from .io import load as read_yaml
from .resources import unpack


@cache
def _schema(name):
    return Draft202012Validator(read_yaml(DATA / f"{name}.schema.json"))


def check_document(name, path, data):
    error = next(_schema(name).iter_errors(data), None)
    if error:
        raise ValueError(
            f"{path}: {error.json_path}: correct {name} field. {error.message}"
        )


def _element(directory, filename, reader):
    path = directory / filename
    item = reader(path)
    check_document("element", path, item)
    field = "metadata.name" if "apiVersion" in item else "id"
    item = unpack(item)
    if item["id"] != path.stem:
        raise ValueError(
            f"{path}: $.{field}: {item['id']!r} must match filename stem {path.stem!r}"
        )
    return item


def load(path, *, view=None, reader=read_yaml):
    """Load a full project, a selected view's dependencies, or legacy YAML."""
    path = Path(path)

    def read_element(child):
        if child.is_symlink() or not child.is_file():
            raise ValueError(
                f"{child}: provide a regular element file without symlinks"
            )
        return reader(child)

    def children(directory):
        if directory.is_symlink() or (directory.exists() and not directory.is_dir()):
            raise ValueError(
                f"{directory}: use a local element directory without symlinks"
            )
        return directory.glob("*.yaml")

    return expand_project(path, reader(path), read_element, children, view)


def expand_project(path, data, reader, children, view=None):
    """Expand parsed YAML using the caller's file lookup and directory listing."""
    if (
        isinstance(data, list)
        and data
        and isinstance(data[0], dict)
        and "apiVersion" in data[0]
    ):
        check_document("relationship", path, data)
        return [unpack(item) for item in data]
    if not isinstance(data, dict) or (
        "apiVersion" not in data and data.get("format") != "architecture/v2"
    ):
        return data
    if "apiVersion" in data and data.get("kind") != "Architecture":
        check_document("element", path, data)
        return unpack(data)
    check_document("project", path, data)
    data = unpack(data)
    for section in ("relationships", "views"):
        data[section] = [unpack(item) for item in data[section]]
    directory = path.parent / data["elements"]
    entries = children(directory)

    if view is not None:
        selected = [v for v in data["views"] if v["id"] == view]
        if len(selected) != 1:
            raise ValueError(
                f"{path}: $.views: choose a unique existing view ID, got {view!r}"
            )
        data["views"] = selected
        edges = {edge["ref"] for edge in selected[0]["edges"]}
        data["relationships"] = [r for r in data["relationships"] if r["id"] in edges]

    files = {}
    for i, current in enumerate(data["views"]):
        for j, entry in enumerate(current["nodes"]):
            node = {"file": entry} if isinstance(entry, str) else entry
            filename = node.pop("file")
            files.setdefault(filename, f"$.views[{i}].nodes[{j}] (id={current['id']})")
            node["ref"] = Path(filename).stem
            current["nodes"][j] = node

    if view is None:
        for child in sorted(entries):
            files.setdefault(child.name, "$.elements")
    data["elements"] = []
    for filename, origin in files.items():
        try:
            data["elements"].append(_element(directory, filename, reader))
        except (ValueError, OSError) as exc:
            raise ValueError(f"{path}: {origin}: {exc}") from exc
    data["format"] = "architecture/v1"
    return data
