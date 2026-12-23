import argparse
import json
import sqlite3
import subprocess
import sys
from pathlib import Path

import yaml

from . import export_json, list_types, load, resolve_view, store, validate
from .analysis import impact
from .diagnostics import diagnostics as issues
from .discovery import inventory, reconcile
from .exchange import export_xml, import_xml
from .io import DATA
from .io import load as read_yaml
from .kinds import describe_kind, with_kind_context
from .project import check_document
from .quality import check_policy
from .resources import template
from .review import compare
from .scaffold import create
from .scaffold import scaffold as starter_project


def create_template(args):
    record = template(list_types(), args.kind)
    spec = record["spec"]
    relationship = "source" in spec
    for field in ("name", "title"):
        if (value := getattr(args, field)) is not None:
            record["metadata"][field] = value
    for field in ("owner", "system", "lifecycle", "source", "target"):
        if (value := getattr(args, field)) is not None:
            spec[field] = value
    if relationship and (args.source or args.target) and args.title is None:
        record["metadata"].pop("title")
    document = [record] if relationship else record
    check_document(
        "relationship" if relationship else "element",
        args.output or args.kind,
        document,
    )
    if args.output is None:
        sys.stdout.write(export_json(document))
        return
    if not relationship and args.output.name != record["metadata"]["name"] + ".yaml":
        raise ValueError("Use <name>.yaml as the element filename")
    with args.output.open("x", encoding="utf-8") as stream:
        yaml.safe_dump(document, stream, sort_keys=False, allow_unicode=True)


def command_parser():
    parser = argparse.ArgumentParser(prog="archiyaml")
    commands = parser.add_subparsers(dest="command", required=True)
    starter = commands.add_parser("scaffold")
    starter.add_argument("starter", choices=["service", "layered"])
    starter.add_argument("output", type=Path)
    commands.add_parser("types")
    commands.add_parser(
        "describe", help="Print a machine-readable kind definition"
    ).add_argument("kind")
    commands.add_parser("init").add_argument("file", type=Path)
    scaffold = commands.add_parser(
        "template",
        help="Customize a catalog example. Use --output for YAML or omit for JSON.",
    )
    scaffold.add_argument("kind")
    for field in ("name", "title", "owner", "system", "lifecycle", "source", "target"):
        scaffold.add_argument("--" + field)
    scaffold.add_argument(
        "--output",
        type=Path,
        help="Create a new YAML file without overwriting existing files",
    )
    for name in ("validate", "export", "view"):
        cmd = commands.add_parser(name)
        cmd.add_argument("file", type=Path)
        cmd.add_argument("--strict", action="store_true")
        if name == "view":
            cmd.add_argument("id")
        if name == "validate":
            cmd.add_argument("--policy", type=Path)
            cmd.add_argument("--json", action="store_true")
        else:
            cmd.add_argument(
                "--with-context",
                action="store_true",
                help="Include definitions for the kinds used in the output",
            )
            cmd.add_argument("--json", action="store_true", help="emit JSON (default)")
    trace = commands.add_parser("impact")
    trace.add_argument("file", type=Path)
    trace.add_argument("start")
    trace.add_argument("--target")
    trace.add_argument("--kind")
    trace.add_argument("--depth", type=int, default=5)
    trace.add_argument("--limit", type=int, default=100)
    trace.add_argument("--direction", default="downstream")
    trace.set_defaults(with_context=False, strict=False)
    diff = commands.add_parser("diff")
    diff.add_argument("file", type=Path)
    diff.add_argument("after", type=Path)
    diff.add_argument("--json", action="store_true")
    for operation in ("import-xml", "export-xml"):
        exchange = commands.add_parser(operation)
        exchange.add_argument("file", type=Path)
        exchange.add_argument("output", type=Path)
    for operation in ("db-init", "db-export", "db-history", "db-restore", "editor"):
        db = commands.add_parser(operation)
        db.add_argument("database", type=Path)
        if operation == "db-init":
            db.add_argument("file", type=Path)
        if operation == "db-export":
            db.add_argument("output", type=Path)
            db.add_argument("--revision", type=int)
        if operation == "db-restore":
            db.add_argument("revision", type=int)
            db.add_argument("--expected", type=int, required=True)
    cloud = commands.add_parser("discover-aws")
    cloud.add_argument("file", type=Path)
    cloud.add_argument("--inventory", type=Path)
    cloud.add_argument("--output", type=Path)
    return parser


def main():
    args = command_parser().parse_args()
    try:
        if args.command == "db-init":
            store.initialize(args.database, load(args.file))
            return 0
        if args.command == "db-export":
            print(
                create(store.read(args.database, args.revision)[1], args.output, False)
            )
            return 0
        if args.command == "db-history":
            print(export_json(store.history(args.database)))
            return 0
        if args.command == "db-restore":
            print(
                store.save(
                    args.database,
                    args.expected,
                    store.read(args.database, args.revision)[1],
                    f"restore {args.revision}",
                )
            )
            return 0
        if args.command == "editor":
            try:
                from .editor import editor
            except ImportError as exc:
                raise ValueError(
                    "Install archiyaml[api] to run the stdio editor"
                ) from exc
            store.read(args.database)
            editor(args.database).run()
            return 0
        if args.command == "discover-aws":
            original = load(args.file)
            store.encode(original)
            try:
                updated, changes = reconcile(original, inventory(args.inventory))
            except (TypeError, AttributeError, KeyError) as exc:
                raise ValueError("Expected EC2 describe-instances JSON") from exc
            if args.output:
                create(updated, args.output, False)
            print(export_json(changes))
            return 0
        if args.command == "import-xml":
            print(create(import_xml(args.file.read_bytes()), args.output, False))
            return 0
        if args.command == "export-xml":
            payload = export_xml(load(args.file))
            with args.output.open("xb") as stream:
                stream.write(payload)
            return 0
        if args.command == "diff":
            snapshots = []
            for path in (args.file, args.after):
                model = load(path)
                report = validate(model, file=path)
                if report["errors"]:
                    raise ValueError("\n".join(report["errors"]))
                snapshots.append(model)
            changes = compare(*snapshots)
            if args.json:
                sys.stdout.write(export_json(changes))
                return 0
            for change in changes:
                detail = (
                    json.dumps(change["record"], ensure_ascii=False)
                    if "record" in change
                    else f"{change['field']} {json.dumps(change['before'], ensure_ascii=False)} → {json.dumps(change['after'], ensure_ascii=False)}"
                )
                print(change["change"], change["section"], change["id"], detail)
            return 0
        if args.command == "scaffold":
            starter_project(args.output, args.starter)
            print(args.output / "architecture.yaml")
            return 0
        if args.command == "template":
            create_template(args)
            return 0
        if args.command == "init":
            content = (DATA / "base.yaml").read_bytes()
            directory = args.file.parent / "elements"
            if directory.is_symlink():
                raise ValueError(f"{directory}: use a directory without symlinks")
            directory.mkdir(exist_ok=True)
            with args.file.open("xb") as out:
                out.write(content)
            return 0
        if args.command == "describe":
            result = describe_kind(args.kind)
        elif args.command == "types":
            result = list_types()
        else:
            selected = getattr(args, "id", None)
            result = load(args.file, view=selected)
            diagnostics = validate(
                result, args.strict, args.file, partial=selected is not None
            )
            if args.command == "validate" and args.policy and not diagnostics["errors"]:
                for finding in check_policy(result, read_yaml(args.policy)):
                    diagnostics[finding["severity"] + "s"].append(
                        f"{args.file}: $.policy (id={finding['id']}): policy {finding['rule']} requires {finding['field']}"
                    )
            if args.command == "validate" and args.json:
                print(export_json(issues(diagnostics, args.file)), end="")
                return int(bool(diagnostics["errors"]))
            for level, messages in diagnostics.items():
                for message in messages:
                    print(level, message, file=sys.stderr)
            if diagnostics["errors"]:
                return 1
            if args.command == "validate":
                print(f"{args.file}: valid", file=sys.stderr)
                return 0
            if args.command == "view":
                result = resolve_view(result, args.id)
            if args.command == "impact":
                result = impact(
                    result,
                    args.start,
                    args.depth,
                    args.direction,
                    args.kind,
                    args.target,
                    args.limit,
                )
            if args.with_context:
                result = with_kind_context(result)
        sys.stdout.write(export_json(result))
        return 0
    except (
        OSError,
        ValueError,
        KeyError,
        sqlite3.Error,
        subprocess.SubprocessError,
    ) as exc:
        if args.command == "validate" and args.json:
            print(
                export_json(issues({"errors": [str(exc)], "warnings": []}, args.file)),
                end="",
            )
            return 1
        print(f"{getattr(args, 'file', 'catalog')}: {exc}", file=sys.stderr)
        return 1
