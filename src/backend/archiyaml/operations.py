"""Reference-aware changes to YAML records and view membership."""

import json
import re
from copy import deepcopy

from .editing import document, ident, render, save_changes, scalar, validate_changes
from .history import files_for
from .io import parse_yaml
from .kinds import describe_kind
from .queries import SECTIONS, lookup
from .resources import CATALOG_FIELDS
from .scaffold import check, resource
from .terminal import status


def body(item):
    return item.get("spec", item)


def change_id(item, new):
    if "apiVersion" in item:
        item["metadata"]["name"] = scalar(new)
    else:
        item["id"] = scalar(new)


def references(project, raw, old, new):
    for relation in project["relationships"]:
        link = body(relation)
        for key in ("source", "target"):
            if link[key] == old:
                link[key] = scalar(new)
    for view in project["views"]:
        for section in ("nodes", "edges"):
            entries = body(view)[section]
            for i, entry in enumerate(entries):
                if isinstance(entry, str):
                    if entry == old + ".yaml":
                        entries[i] = new + ".yaml"
                elif entry.get("file") == old + ".yaml":
                    entry["file"] = new + ".yaml"
                elif entry.get("ref") == old:
                    entry["ref"] = scalar(new)
    meta = project if "apiVersion" in raw else raw["model"]
    for decision in meta.get("properties", {}).get("archiyaml.decisions", []):
        decision["refs"] = [
            scalar(new) if ref == old else ref for ref in decision["refs"]
        ]


def metadata(item, args):
    spec = body(item)
    meta = item.setdefault("metadata", {})
    if args.command == "tag":
        tags = meta.setdefault("tags", [])
        if args.field not in tags:
            tags.append(scalar(args.field))
        return
    if args.command == "label":
        key, sep, value = args.field.partition("=")
        if not sep or not key or not value:
            raise ValueError("Use label ID KEY=VALUE")
        meta.setdefault("labels", {})[scalar(key)] = scalar(value)
        return
    field = args.field
    if field in CATALOG_FIELDS:
        fields = spec if "apiVersion" in item else meta
    elif field.startswith("properties.") and len(field) > 11:
        fields = spec.setdefault("properties", {})
        field = field[11:]
    elif field in ("title", "name", "description"):
        fields = meta if "apiVersion" in item else item
        if field != "description":
            field = "title" if "apiVersion" in item else "name"
    else:
        raise ValueError(
            "Choose owner, lifecycle, system, title, description or properties.KEY"
        )
    if args.command == "unset":
        if field not in fields:
            raise ValueError(f"No such field {field}")
        del fields[field]
    else:
        fields[scalar(field)] = (
            json.loads(args.value) if args.json_value else scalar(args.value)
        )
    if not meta and "apiVersion" not in item:
        item.pop("metadata", None)


def modify(args):
    path = args.file
    if path.is_symlink():
        raise ValueError("Choose a regular manifest")
    model, files = files_for(path)
    check(model, False, path)
    raw = document(files[path], path)
    project = body(raw)
    action = args.command
    if action in ("set", "unset", "tag", "label"):
        args.resource = next(
            (
                k
                for k in ("object", "relation", "view")
                if any(r["id"] == args.id for r in model[SECTIONS[k]])
            ),
            None,
        )
        if not args.resource:
            raise ValueError(f"Unknown ID {args.id}")
    section = SECTIONS[args.resource]
    lookup(model, args.resource, args.id)
    separate = section == "elements" and isinstance(project["elements"], str)
    file = path.parent / project["elements"] / (args.id + ".yaml") if separate else path
    record = (
        document(files[file], file)
        if separate
        else next(r for r in project[section] if ident(r) == args.id)
    )
    changes = {}
    if action in ("rename", "clone"):
        if not re.fullmatch(r"[a-z][a-z0-9._-]*", args.new):
            raise ValueError("Choose a lowercase ID starting with a letter")
        if action == "clone":
            record = deepcopy(record)
            if not separate:
                project[section].append(record)
        else:
            references(project, raw, args.id, args.new)
        change_id(record, args.new)
        if separate:
            dest = file.with_name(args.new + ".yaml")
            if dest.exists() or dest.is_symlink():
                raise ValueError(f"{dest} already exists")
            changes[dest] = render(record)
            if action == "rename":
                changes[file] = None
    elif action == "move":
        if section != "elements":
            raise ValueError("Only objects have a group")
        info = describe_kind(args.kind or record.get("kind") or record["type"])
        if info["category"] != "element" or info["group"] != args.group:
            raise ValueError(
                f"Choose --kind from the {args.group} group. See archiyaml types."
            )
        record["kind" if "apiVersion" in record else "type"] = info["kind"]
        annotations = record.get("metadata", {}).get("annotations", {})
        if "archiyaml.io/kind-ref" in annotations:
            annotations["archiyaml.io/kind-ref"] = info["uri"]
        body(record)["group"] = scalar(args.group)
    else:
        metadata(record, args)
    if separate and action not in ("rename", "clone"):
        changes[file] = render(record)
    if raw != parse_yaml(files[path], path):
        changes[path] = render(raw)
    return commit(args, files, changes)


def commit(args, files, changes):
    changes = {k: v for k, v in changes.items() if files.get(k) != v}
    if not changes:
        print("No changes.")
        return 0
    validate_changes(args.file, files, changes, args.strict)
    if not args.dry_run:
        save_changes(files, changes)
    status(
        ("Preview " if args.dry_run else "Saved ") + args.id,
        list(changes),
        preview=args.dry_run,
    )
    return 0


def view_change(args, model, files, raw):
    project = body(raw)
    views = project["views"]
    split = isinstance(project["elements"], str)
    current = next((v for v in views if ident(v) == args.id), None)
    if args.command == "add":
        if current:
            raise ValueError("View already exists")
        ids = list(dict.fromkeys(args.objects or []))
        for name in ids:
            lookup(model, "object", name)
        links = [
            r["id"]
            for r in model["relationships"]
            if r["source"] in ids and r["target"] in ids
        ]
        view = {
            "id": scalar(args.id),
            "name": scalar(args.title or args.id),
            "direction": args.direction or "TB",
            "nodes": [{"ref": scalar(i)} for i in ids],
            "edges": [{"ref": scalar(i)} for i in links],
        }
        if args.description:
            view["description"] = scalar(args.description)
        if "apiVersion" in raw:
            view = resource(view, "View")
        elif split:
            view["nodes"] = [i + ".yaml" for i in ids]
        views.append(view)
    elif not current:
        raise ValueError(f"Unknown view {args.id}")
    elif args.command == "delete":
        views.remove(current)
    elif args.command == "edit":
        from .editing import update

        if args.kind or args.view:
            raise ValueError("Use --title, --description or --direction for views")
        update(current, args, False)
        if args.direction:
            body(current)["direction"] = args.direction
    elif args.operation == "layout":
        if not args.direction:
            raise ValueError("Supply --direction LR, RL, TB or BT")
        body(current)["direction"] = args.direction
    else:
        if (
            len(args.members) != 2
            or args.members[0] not in SECTIONS
            or args.members[0] == "view"
        ):
            raise ValueError("Use add/remove object|relation ID")
        kind, member = args.members
        lookup(model, kind, member)
        key = "nodes" if SECTIONS[kind] == "elements" else "edges"
        entries = body(current)[key]
        normalized = lookup(model, "view", args.id)[key]
        if args.operation == "add":
            entries.append(
                member + ".yaml"
                if split and key == "nodes"
                else {"ref": scalar(member)}
            )
        else:
            idx = next(
                (i for i, n in enumerate(normalized) if n["ref"] == member), None
            )
            if idx is None:
                raise ValueError("Record is not in this view")
            del entries[idx]
    return commit(args, files, {args.file: render(raw)})


def view_action(args):
    from . import resolve_view

    if args.file.is_symlink():
        raise ValueError("Choose a regular manifest")
    model, files = files_for(args.file)
    check(model, False, args.file)
    if args.operation == "preview":
        view = resolve_view(model, args.id)
        print(view["view"]["name"], view["view"].get("direction", "TB"))
        for item in view["elements"]:
            print(f"[{item['id']}] {item.get('name', '')}")
        for edge in view["relationships"]:
            print(
                f"[{edge['source']}] ── {edge['type']} ({edge['id']}) ──▶ [{edge['target']}]"
            )
        return 0
    return view_change(args, model, files, document(files[args.file], args.file))


def fix(args):
    """Only collapse identical repeated view entries. Keep conflicting layouts."""
    if args.file.is_symlink():
        raise ValueError("Choose a regular manifest")
    model, files = files_for(args.file)
    raw = document(files[args.file], args.file)
    changed = False
    for view, original in zip(model["views"], body(raw)["views"]):
        for key in ("nodes", "edges"):
            seen = []
            keep = []
            for item, entry in zip(view[key], body(original)[key]):
                if item in seen:
                    changed = True
                else:
                    seen.append(item)
                    keep.append(entry)
            body(original)[key] = keep
    if changed:
        changes = {args.file: render(raw)}
        validate_changes(args.file, files, changes, args.strict)
        save_changes(files, changes)
