"""Plan, validate and journal project-wide changes before writing any file."""

import argparse
import sys
import time
from pathlib import Path
from tempfile import TemporaryDirectory

from . import load, operations
from .editing import document, ident, render, save_changes, validate_changes
from .interactive import ask, choose
from .io import DATA
from .preview import revision
from .scaffold import check, create

# Node -> artifact -> component -> function -> service -> process.
BLUEPRINTS = {
    "microservices": (
        "Order services",
        "Container host",
        "Order image",
        "Order API",
        "Process order",
        "Ordering",
        "Fulfill order",
    ),
    "aws": (
        "AWS order processing",
        "Amazon ECS cluster",
        "ECR image",
        "Checkout task",
        "Submit purchase",
        "Checkout API",
        "Accept order",
    ),
    "azure": (
        "Azure customer portal",
        "Azure App Service plan",
        "Portal package",
        "Customer portal",
        "Register account",
        "Registration API",
        "Onboard customer",
    ),
    "enterprise": (
        "Enterprise lending",
        "Core banking host",
        "Lending package",
        "Loan system",
        "Assess risk",
        "Credit decision",
        "Approve loan",
    ),
    "kubernetes": (
        "Kubernetes delivery",
        "Worker node",
        "OCI image",
        "Inventory pod",
        "Reserve stock",
        "Inventory API",
        "Allocate stock",
    ),
}


def blueprint(name):
    title, *labels = BLUEPRINTS[name]
    model = load(DATA / "starter.yaml")
    model["model"] = {"id": name, "name": title}
    types = [
        ("technology", "Node"),
        ("technology", "Artifact"),
        ("application", "ApplicationComponent"),
        ("application", "ApplicationFunction"),
        ("application", "ApplicationService"),
        ("business", "BusinessProcess"),
    ]
    ids = ["runtime", "package", "component", "function", "service", "process"]
    model["elements"] = [
        {"id": i, "group": g, "type": k, "name": n}
        for i, (g, k), n in zip(ids, types, labels)
    ]
    model["relationships"] = [
        {"id": "link-" + a, "source": a, "target": b, "type": k}
        for a, b, k in zip(
            ids,
            ids[1:],
            ["Assignment", "Realization", "Assignment", "Realization", "Serving"],
        )
    ]
    model["views"] = [
        {
            "id": i,
            "name": n,
            "nodes": [{"ref": x} for x in group],
            "edges": [{"ref": "link-" + x} for x in group[:-1]],
        }
        for i, n, group in [
            ("overview", title, ids),
            ("deployment", "Deployment", ids[:3]),
            ("service-map", "Service delivery", ids[2:]),
        ]
    ]
    return model


def initialize(args):
    if args.command == "templates":
        for key, row in BLUEPRINTS.items():
            print(key, "—", row[0])
        return 0
    if args.command == "wizard":
        args.template = choose("Template", BLUEPRINTS)
    model = blueprint(args.template)
    if args.command == "wizard":
        model["model"]["name"] = ask("Project title", model["model"]["name"])
        owner = ask("Owner (optional)")
        if owner:
            for e in model["elements"]:
                e["metadata"] = {"owner": owner}
    path = args.file
    if path.exists() or path.is_symlink():
        raise FileExistsError(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    folder = path.parent / "elements"
    if folder.is_symlink() or (folder.exists() and any(folder.iterdir())):
        raise ValueError("Choose a project with an empty elements directory")
    with TemporaryDirectory() as tmp:
        manifest = create(model, Path(tmp) / "project", True)
        folder.mkdir(exist_ok=True)
        changes = {
            folder / f.name: f.read_bytes()
            for f in (manifest.parent / "elements").glob("*.yaml")
        }
        changes[path] = manifest.read_bytes()
        save_changes({}, changes, remember=False)
    print(path)
    return 0


def migrate_record(data):
    if isinstance(data, list):
        return sum(migrate_record(v) for v in data)
    if not isinstance(data, dict):
        return 0
    count = 0
    if data.get("apiVersion") == "archyaml/v1":
        data["apiVersion"] = "archiyaml/v1"
        count += 1
    for old, new in (
        ("archyaml.io/kind-ref", "archiyaml.io/kind-ref"),
        ("archyaml.decisions", "archiyaml.decisions"),
    ):
        if old in data:
            if new in data:
                raise ValueError(f"Conflicting keys {old} and {new}")
            data[new] = data.pop(old)
            count += 1
    key = "archiyaml.io/kind-ref"
    if isinstance(data.get(key), str) and data[key].startswith("archyaml://"):
        data[key] = (
            data[key]
            .replace("archyaml://", "archiyaml://", 1)
            .replace("/catalog/archyaml/", "/catalog/archiyaml/")
        )
        count += 1
    return count + sum(migrate_record(v) for v in data.values())


def rewrite(args):
    path = args.file
    if path.is_symlink():
        raise ValueError("Choose a regular manifest")
    files, changes = {}, {}

    def read(p):
        files[p] = p.read_bytes()
        from .io import parse_yaml

        parse_yaml(files[p], p)
        doc = document(files[p], p)
        if args.command == "format" or (
            args.command in ("migrate", "upgrade") and migrate_record(doc)
        ):
            payload = render(doc)
            if payload != files[p]:
                changes[p] = payload
        return parse_yaml(changes.get(p, files[p]), p)

    model = load(path, reader=read)
    check(model, args.strict, path)
    if args.command == "bulk":
        selected = set(args.ids or ask("Object IDs (space separated)").split())
        if not selected:
            raise ValueError("Choose at least one object")
        field = args.field or choose(
            "Field", ["owner", "system", "lifecycle", "description"]
        )
        value = args.value if args.value is not None else ask("New value")
        if not value.strip():
            raise ValueError("Provide a nonblank value")
        for p, raw in files.items():
            doc = document(raw, p)
            items = operations.body(doc)["elements"] if p == path else [doc]
            if not isinstance(items, list):
                continue
            for item in items:
                if ident(item) in selected:
                    selected.remove(ident(item))
                    operations.metadata(
                        item,
                        argparse.Namespace(
                            command="set", field=field, value=value, json_value=False
                        ),
                    )
                    changes[p] = render(doc)
        if selected:
            raise ValueError("Unknown objects: " + ", ".join(sorted(selected)))
    validate_changes(path, files, changes, args.strict)
    if changes and not args.dry_run:
        save_changes(files, changes)
    for p in changes:
        print("Would update" if args.dry_run else "Updated", p)
    if not changes:
        print("No changes.")
    return 0


def watch(args):
    previous = None
    while True:
        try:
            current = revision(args.file)
            if current != previous:
                warnings = check(load(args.file), args.strict, args.file)
                print(args.file, "valid", *warnings, sep="\n", flush=True)
                previous = current
        except (ValueError, OSError, AttributeError, KeyError, TypeError) as exc:
            if previous != str(exc):
                print(exc, file=sys.stderr, flush=True)
            previous = str(exc)
        time.sleep(1)
