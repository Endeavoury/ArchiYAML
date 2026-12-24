"""Publish a validated model as one project with reusable element files."""

import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import yaml

from . import load, resolve_view, validate
from .io import DATA
from .resources import API_VERSION, CATALOG_FIELDS


def scaffold(output, starter):
    model = load(DATA / "starter.yaml")
    if starter == "service":
        model["elements"] = model["elements"][2:4]
        model["relationships"] = model["relationships"][2:3]
        model["views"] = model["views"][2:3]
    create(model, output, True)


def resource(item, kind=None):
    spec = item.copy()
    metadata = {"name": spec.pop("id"), **spec.pop("metadata", {})}
    for key in CATALOG_FIELDS:
        if key in metadata:
            spec[key] = metadata.pop(key)
    for key, field in (("name", "title"), ("description", "description")):
        if key in spec:
            metadata[field] = spec.pop(key)
    if kind == "View":
        nodes = []
        for entry in spec["nodes"]:
            node = entry.copy()
            filename = node.pop("ref") + ".yaml"
            nodes.append({"file": filename, **node} if node else filename)
        spec["nodes"] = nodes
    return {
        "apiVersion": API_VERSION,
        "kind": kind or spec.pop("type"),
        "metadata": metadata,
        "spec": spec,
    }


def write(path, data):
    with path.open("x", encoding="utf-8") as stream:
        yaml.safe_dump(data, stream, sort_keys=False, allow_unicode=True)


def check(model, strict, origin):
    result = validate(model, strict=strict, file=origin)
    if result["errors"]:
        raise ValueError("\n".join(result["errors"]))
    return result["warnings"]


def create(model, output, strict, *, existing_root=False):
    if existing_root:
        for path in (output / "architecture.yaml", output / "elements"):
            if path.exists() or path.is_symlink():
                raise ValueError(
                    f"{path} already exists. Choose a new directory with --output."
                )
    warnings = check(model, strict, "stdin")
    project = resource(model["model"], "Architecture")
    project["spec"].update(
        archimate=model["archimate"],
        elements="elements",
        relationships=[resource(r) for r in model["relationships"]],
        views=[resource(v, "View") for v in model["views"]],
    )
    if not existing_root:
        output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output if existing_root else output.parent) as tmp:
        folder = Path(tmp)
        elements = folder / "elements"
        elements.mkdir()
        for item in model["elements"]:
            write(elements / (item["id"] + ".yaml"), resource(item))
        manifest = folder / "architecture.yaml"
        write(manifest, project)
        saved = load(manifest)
        check(saved, strict, manifest)
        for view in model["views"]:
            if resolve_view(saved, view["id"]) != resolve_view(model, view["id"]):
                raise ValueError(f"View {view['id']} changed during conversion")
        if not existing_root:
            output.mkdir()
        destination = output / elements.name
        elements.rename(destination)
        try:
            if existing_root:
                # A concurrent scan or editor must never lose its manifest.
                data = manifest.read_bytes()
                with (output / manifest.name).open("xb") as stream:
                    stream.write(data)
            else:
                manifest.rename(output / manifest.name)
        except OSError:
            destination.rename(elements)
            raise
    for warning in warnings:
        print(warning, file=sys.stderr)
    return output / manifest.name
