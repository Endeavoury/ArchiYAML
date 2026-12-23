"""Edit model records in their original YAML documents."""

import argparse
import io
import re
import shlex
import subprocess
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

from yaml import SafeLoader

from . import history, load, preferences
from .io import parse_yaml
from .kinds import describe_kind
from .project import expand_project
from .queries import filters, listing
from .resources import API_VERSION, CATALOG_FIELDS
from .scaffold import check
from .terminal import DEFAULT_MODEL, diagnostic, model_argument, status

RESOURCES = ("object", "element", "relation", "relationship", "view")


def add_commands(commands):
    for action, summary, examples in (
        (
            "list",
            "Show IDs, kinds, titles and relationship endpoints",
            ("object", "relation"),
        ),
        (
            "add",
            "Create an object or relationship",
            (
                'object tracking --kind ApplicationService --title "Order tracking"',
                "relation supports --kind Serving --source tracking --target fulfill",
            ),
        ),
        (
            "edit",
            "Open YAML in vi, or update record fields with flags",
            (
                "",
                "orders.yaml",
                "object tracking",
                "relation supports",
                'object tracking --title "Shipment tracking"',
                'relation supports --description "Tracking supports fulfillment"',
            ),
        ),
        (
            "delete",
            "Remove an object or relationship",
            (
                "relation supports",
                "object tracking --cascade --dry-run",
            ),
        ),
    ):
        usage = "%(prog)s {object,relation,view} [file]"
        if action != "list":
            usage += " id"
        if action == "add":
            usage += " [--kind KIND]"
        if action == "edit":
            usage = "%(prog)s [file] [--strict] [--dry-run]\n       " + usage
        cmd = commands.add_parser(
            action,
            help=summary,
            usage=usage + " [options]",
            description=summary,
            epilog="Examples\n"
            + "\n".join(
                f"  archiyaml {action} {example}".rstrip() for example in examples
            ),
        )
        cmd.set_defaults(handler=run_edit)
        if action == "edit":
            cmd.add_argument(
                "targets",
                nargs="*",
                metavar="target",
                help="A file (default ./architecture.yaml), or object/relation [file] id. Omit field flags to open vi.",
            )
        else:
            cmd.add_argument(
                "resource",
                choices=RESOURCES,
                metavar="resource",
                help="object (element) or relation (relationship)",
            )
            model_argument(cmd)
            if action == "add":
                cmd.set_defaults(file=None)
            if action == "list":
                filters(cmd)
                continue
            cmd.add_argument(
                "id",
                nargs="?" if action == "add" else None,
                help="Stable ID, for example order-tracking",
            )
        cmd.add_argument(
            "--dry-run",
            action="store_true",
            help="Validate and preview changes without writing files",
        )
        cmd.add_argument(
            "--strict", action="store_true", help="Reject unchecked relationship rules"
        )
        if action == "delete":
            cmd.add_argument(
                "--cascade",
                action="store_true",
                help="Also remove dependent relationships and affected view entries",
            )
            continue
        cmd.add_argument(
            "--kind",
            "--type",
            required=False,
            help="ArchiMate kind, for example ApplicationService or Serving",
        )
        cmd.add_argument(
            "--title",
            "--name",
            help="Display name (defaults to the ID for new objects)",
        )
        cmd.add_argument(
            "--direction",
            choices=("TB", "BT", "LR", "RL"),
            help="View layout direction",
        )
        if action == "add":
            cmd.add_argument(
                "--objects",
                nargs="+",
                help="Generate a view from object IDs and connecting relationships",
            )
        cmd.add_argument("--description", help="Explain the purpose of this record")
        for field in CATALOG_FIELDS:
            cmd.add_argument("--" + field, help=f"Set the catalog {field}")
        cmd.add_argument("--source", help="Relationship source ID")
        cmd.add_argument("--target", help="Relationship target ID")
        cmd.add_argument("--label", help="Item transferred by a Flow")
        cmd.add_argument(
            "--access-mode",
            choices=("read", "write", "readWrite", "unspecified"),
            help="Access relationship mode",
        )
        cmd.add_argument("--strength", help="Influence strength, e.g. --strength=++")
        cmd.add_argument(
            "--directed",
            action=argparse.BooleanOptionalAction,
            help="Set Association direction",
        )
        cmd.add_argument(
            "--view",
            action="append",
            default=[],
            help="Include this record in an existing view (repeatable)",
        )


def ident(record):
    return record["metadata"]["name"] if "apiVersion" in record else record["id"]


def scalar(value):
    """Quote CLI strings like 'on' that the model reader treats as booleans."""
    from ruamel.yaml.scalarstring import SingleQuotedScalarString

    if isinstance(value, str):
        for _, pattern in SafeLoader.yaml_implicit_resolvers.get(value[:1], ()):
            if pattern.match(value):
                return SingleQuotedScalarString(value)
    return value


def update(record, args, relation):
    resource = "apiVersion" in record
    spec = record["spec"] if resource else record
    meta = record["metadata"] if resource else record
    if args.kind:
        info = describe_kind(args.kind)
        allowed = ("relationship",) if relation else ("element", "connector")
        if info["category"] not in allowed:
            raise ValueError(f"{args.kind} is not a valid {args.resource} kind")
        record["kind" if resource else "type"] = info["kind"]
        if not relation:
            spec["group"] = info["group"]
        annotation = meta.get("annotations", {})
        if "archiyaml.io/kind-ref" in annotation:
            annotation["archiyaml.io/kind-ref"] = info["uri"]
    title = args.title
    if args.command == "add" and not relation and title is None:
        title = args.id
    if title is not None:
        meta["title" if resource else "name"] = scalar(title)
    if args.description is not None:
        meta["description"] = scalar(args.description)
    for field in CATALOG_FIELDS:
        if (value := getattr(args, field)) is not None:
            catalog = spec if resource else record.setdefault("metadata", {})
            catalog[field] = scalar(value)
    for field in ("source", "target", "accessMode", "strength", "directed", "label"):
        value = getattr(args, "access_mode" if field == "accessMode" else field)
        if value is not None:
            if not relation:
                raise ValueError(f"{field} applies only to relationships")
            spec[field] = scalar(value)
    if relation and not (spec.get("source") and spec.get("target")):
        raise ValueError("Supply both --source and --target for a relationship")


def cascade(model, project, args):
    removed = {args.id}
    while True:
        links = {
            r["id"]
            for r in model["relationships"]
            if r["source"] in removed or r["target"] in removed
        }
        if links <= removed:
            break
        removed.update(links)
    affected = set()
    for view, raw in zip(model["views"], project["views"]):
        for section in ("nodes", "edges"):
            entries = raw.get("spec", raw)[section]
            for i in reversed(range(len(entries))):
                if view[section][i]["ref"] in removed:
                    affected.add(view["id"])
                    del entries[i]
    if (len(removed) > 1 or affected) and not args.cascade:
        refs = ", ".join(sorted((removed - {args.id}) | affected))
        raise ValueError(
            f"Referenced by {refs}. Preview removal with --cascade --dry-run"
        )
    for link in list(project["relationships"]):
        if ident(link) in removed:
            project["relationships"].remove(link)
    return removed, affected


def document(original, path):
    from ruamel.yaml import YAML
    from ruamel.yaml.error import YAMLError

    yaml = YAML()
    yaml.preserve_quotes = True
    try:
        data = yaml.load(original)
    except YAMLError as exc:
        raise ValueError(str(exc)) from exc
    if data != parse_yaml(original, path):
        raise ValueError(f"{path}: ambiguous YAML values. Quote strings before editing")
    return data


def render(doc):
    from ruamel.yaml import YAML
    from ruamel.yaml.error import YAMLError

    yaml = YAML()
    yaml.width = 100
    stream = io.StringIO()
    try:
        yaml.dump(doc, stream)
    except YAMLError as exc:
        raise ValueError(str(exc)) from exc
    payload = stream.getvalue().encode()
    if parse_yaml(payload, "edited YAML") != doc:
        raise ValueError(
            "YAML value changed during serialization. Quote ambiguous strings"
        )
    return payload


def replace(path, content):
    if content is None:
        path.unlink()
    elif not path.exists():
        with path.open("xb") as stream:
            stream.write(content)
    else:
        with NamedTemporaryFile(dir=path.parent, delete=False) as stream:
            temp = Path(stream.name)
            try:
                stream.write(content)
                stream.close()
                temp.chmod(path.stat().st_mode & 0o777)
                temp.replace(path)
            finally:
                temp.unlink(missing_ok=True)


def validate_changes(path, originals, changes, strict):
    proposed = {**originals, **changes}

    def proposed_read(file):
        if not proposed.get(file):
            raise ValueError(f"Missing element {file}")
        return parse_yaml(proposed[file], file)

    candidate = expand_project(
        path,
        proposed_read(path),
        proposed_read,
        lambda folder: [
            p
            for p, content in proposed.items()
            if p != path and content and p.parent == folder
        ],
    )
    for warning in check(candidate, strict, path):
        diagnostic("Warning", warning)
    return candidate


def save_changes(originals, changes, *, remember=True):
    if not remember:
        return write_files(originals, changes)
    path = next(iter(originals))
    with history.journal(path) as db:
        history.record(db, path, originals, changes)
        write_files(originals, changes)


def write_files(originals, changes):
    """Check for concurrent edits and undo prior writes if a later one fails."""
    written = []
    try:
        for file, payload in changes.items():
            if file.is_symlink() or (
                file.read_bytes() if file.exists() else None
            ) != originals.get(file):
                raise ValueError(f"{file} changed during editing. Retry")
            replace(file, payload)
            written.append(file)
    except (OSError, ValueError):
        for file in reversed(written):
            replace(file, originals.get(file))
        raise


def edit_target(args):
    """Distinguish a whole manifest from a named record and field updates."""
    targets = args.targets
    fields = (
        "kind",
        "direction",
        "title",
        "description",
        *CATALOG_FIELDS,
        "source",
        "target",
        "label",
        "access_mode",
        "strength",
        "directed",
    )
    flags = bool(args.view) or any(getattr(args, field) is not None for field in fields)
    args.file = DEFAULT_MODEL
    if targets and targets[0] in RESOURCES:
        if len(targets) not in (2, 3):
            raise ValueError("Supply the record ID after the object or relation")
        args.resource, args.id = targets[0], targets[-1]
        if len(targets) == 3:
            args.file = Path(targets[1])
    else:
        if flags or len(targets) > 1:
            raise ValueError(
                "Use archiyaml edit [file] or archiyaml edit object|relation [file] id"
            )
        args.resource = None
        if targets:
            args.file = Path(targets[0])
    return not flags


def edit_in_vi(args, originals, file, *, inline=None):
    """Validate a private draft and commit only if its source is unchanged."""
    original = originals[file]
    if inline is not None:
        manifest, entries, index = inline
        original = render(entries[index])
    with TemporaryDirectory(prefix="archiyaml-") as folder:
        draft = Path(folder) / (args.id + ".yaml" if inline is not None else file.name)
        draft.write_bytes(original)
        subprocess.run(
            [*shlex.split(preferences.read().get("editor", "vi")), str(draft)],
            check=True,
        )
        edited = draft.read_bytes()
        if edited == original:
            print("No changes.")
            return 0
        try:
            if args.resource:
                record = parse_yaml(edited, draft.name)
                if not isinstance(record, dict):
                    raise ValueError("Expected one YAML record")
                metadata = record.get("metadata") if "apiVersion" in record else record
                key = "name" if "apiVersion" in record else "id"
                if not isinstance(metadata, dict) or metadata.get(key) != args.id:
                    raise ValueError(f"Keep the record ID {args.id!r}")
            if inline is not None:
                entries[index] = document(edited, draft.name)
                edited = render(manifest)

            def read(path):
                return (
                    parse_yaml(edited, path)
                    if path == file
                    else parse_yaml(path.read_bytes(), path)
                )

            candidate = load(args.file, reader=read)
            for warning in check(candidate, args.strict, args.file):
                diagnostic("Warning", warning)
            if not args.dry_run:
                save_changes(originals, {file: edited})
        except (ValueError, OSError) as exc:
            with NamedTemporaryFile(
                prefix="archiyaml-recovery-", suffix=".yaml", delete=False
            ) as recovery:
                recovery.write(draft.read_bytes())
            raise ValueError(f"{exc}\nDraft saved at {recovery.name}") from exc
    verb = "Would edit" if args.dry_run else "Edited"
    status(
        f"{verb} {args.id if args.resource else 'model'}", [file], preview=args.dry_run
    )
    return 0


def run_edit(args):
    vi = args.command == "edit" and edit_target(args)
    if args.explicit:
        args.file = args.explicit
    path = args.file
    if path.is_symlink():
        raise ValueError("Use a regular manifest without symlinks")
    if vi and not args.resource:
        return edit_in_vi(args, {path: path.read_bytes()}, path)
    originals = {}

    def read(file):
        originals[file] = file.read_bytes()
        return parse_yaml(originals[file], file)

    model = load(path, reader=read)
    check(model, False, path)
    relation = args.resource in ("relation", "relationship")
    section = (
        "views"
        if args.resource == "view"
        else ("relationships" if relation else "elements")
    )
    if args.command == "list":
        return listing(args, model)
    if args.command == "add" and (
        not args.id or (section != "views" and not args.kind)
    ):
        from .interactive import wizard

        wizard(args, model)
    if section != "views" and (
        getattr(args, "direction", None) or getattr(args, "objects", None)
    ):
        raise ValueError("Use --direction and --objects with a view")
    if not re.fullmatch(r"[a-z][a-z0-9._-]*", args.id):
        raise ValueError("Use a lowercase ID starting with a letter")
    exists = any(item["id"] == args.id for item in model[section])
    if args.command == "add" and exists:
        raise ValueError(f"{args.id} already exists. Use edit instead")
    if args.command != "add" and not exists:
        raise ValueError(f"Unknown {args.resource} ID {args.id}")

    manifest = document(originals[path], path)
    project = manifest.get("spec", manifest)
    directory = (
        path.parent / project["elements"]
        if isinstance(project["elements"], str)
        else None
    )
    if section == "views" and not vi:
        from .operations import view_change

        return view_change(args, model, originals, manifest)
    separate = directory is not None and section == "elements"
    changes = {}
    affected = set()
    ids = {args.id}
    if args.command == "delete":
        ids, affected = cascade(model, project, args)
    if separate:
        file = directory / (args.id + ".yaml")
        if file.is_symlink() or (not exists and file.exists()):
            raise ValueError(f"Refusing to overwrite {file}")
    if vi:
        if separate:
            return edit_in_vi(args, originals, file)
        entries = project[section]
        index = next(i for i, item in enumerate(entries) if ident(item) == args.id)
        return edit_in_vi(args, originals, path, inline=(manifest, entries, index))
    if args.command == "add":
        record = (
            {
                "apiVersion": API_VERSION,
                "kind": args.kind,
                "metadata": {"name": scalar(args.id)},
                "spec": {},
            }
            if "apiVersion" in manifest
            else {"id": scalar(args.id)}
        )
        if not separate:
            project[section].append(record)
    elif args.command == "edit":
        record = (
            document(originals[file], file)
            if separate
            else next(item for item in project[section] if ident(item) == args.id)
        )
    elif not separate and not relation:
        elements = project["elements"]
        elements.remove(next(item for item in elements if ident(item) == args.id))

    if args.command != "delete":
        update(record, args, relation)
        for view_id in set(args.view):
            view = next((v for v in project["views"] if ident(v) == view_id), None)
            if view is None:
                raise ValueError(f"Unknown view {view_id}")
            view = view.get("spec", view)
            key = "edges" if relation else "nodes"
            normalized = next(v for v in model["views"] if v["id"] == view_id)
            if not any(n["ref"] == args.id for n in normalized[key]):
                view[key].append(file.name if separate else {"ref": scalar(args.id)})
                affected.add(view_id)

    if separate:
        if args.command == "delete":
            changes[file] = None
        elif not exists or record != parse_yaml(originals[file], file):
            changes[file] = render(record)
    if manifest != parse_yaml(originals[path], path):
        changes[path] = render(manifest)
    if not changes:
        raise ValueError("No changes. Provide a different value or another --view")

    validate_changes(path, originals, changes, args.strict)
    if not args.dry_run:
        if separate and not directory.exists():
            directory.mkdir()
        save_changes(originals, changes)
    result = {"add": "Added", "edit": "Edited", "delete": "Deleted"}
    verb = "Would " + args.command if args.dry_run else result[args.command]
    lines = ["Views " + ", ".join(sorted(affected))] if affected else []
    lines.extend(map(str, changes))
    status(f"{verb} {', '.join(sorted(ids))}", lines, preview=args.dry_run)
    return 0
