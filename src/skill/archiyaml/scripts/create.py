"""Write a new file-based ArchiYAML project from a validated v1 model."""

import argparse
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import yaml

from archiyaml import load, resolve_view, validate
from archiyaml.io import parse_yaml
from archiyaml.resources import API_VERSION, CATALOG_FIELDS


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


def create(model, output, strict):
    warnings = check(model, strict, "stdin")
    project = resource(model["model"], "Architecture")
    project["spec"].update(
        archimate=model["archimate"],
        elements="elements",
        relationships=[resource(r) for r in model["relationships"]],
        views=[resource(v, "View") for v in model["views"]],
    )
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output.parent) as tmp:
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
        output.mkdir()
        elements.rename(output / elements.name)
        manifest.rename(output / manifest.name)
    for message in warnings:
        print(message, file=sys.stderr)
    print(output / manifest.name)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="New project directory")
    parser.add_argument("--strict", action="store_true", help="Reject unchecked rules")
    args = parser.parse_args()
    try:
        create(parse_yaml(sys.stdin.buffer.read(), "stdin"), args.output, args.strict)
    except (OSError, ValueError, KeyError) as error:
        print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
