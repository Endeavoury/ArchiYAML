import json
import sqlite3
import subprocess
import sys
from importlib.metadata import version
from pathlib import Path

import argcomplete
import yaml

from . import commands as extra
from . import (
    export_json,
    history,
    list_types,
    load,
    operations,
    queries,
    resolve_view,
    store,
    validate,
)
from .analysis import impact
from .diagnostics import diagnostics as issues
from .discovery import inventory, reconcile
from .editing import add_commands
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
from .terminal import (
    DEFAULT_MODEL,
    Parser,
    counts,
    diagnostic,
    home,
    interactive,
    model_argument,
    status,
    write_json,
)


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


class ModelParser(Parser):
    def parse_args(self, *args, **kwargs):
        options = super().parse_args(*args, **kwargs)
        # With two optional positionals argparse fills the first slot first.
        if options.command == "diff" and options.after is None:
            options.after, options.file = options.file, DEFAULT_MODEL
        if options.command == "add" and options.id is None:
            if options.file is None:
                options.file = DEFAULT_MODEL
            elif options.file.suffix not in (".yaml", ".yml"):
                options.id, options.file = str(options.file), DEFAULT_MODEL
        return options


def command_parser():
    parser = ModelParser(
        prog="archiyaml",
        usage="archiyaml COMMAND [options]",
        description="Inspect, edit and validate ArchiYAML architecture models.",
        epilog=(
            "Quick start\n"
            "  archiyaml init\n"
            '  archiyaml add object tracking --kind ApplicationService --title "Order tracking"\n'
            "  archiyaml list object\n"
            "  archiyaml validate --strict\n\n"
            "Omit the model file to use ./architecture.yaml.\n"
            "Run archiyaml COMMAND --help for options and examples."
        ),
    )
    parser.add_argument(
        "--version", action="version", version="ArchiYAML " + version("archiyaml")
    )
    commands = parser.add_subparsers(
        dest="command", required=True, title="Commands", metavar="COMMAND"
    )
    chat = commands.add_parser(
        "chat", help="Design an architecture with an AI assistant"
    )
    chat.add_argument(
        "operation", choices=["setup"], nargs="?", help="Configure a provider and model"
    )
    chat.add_argument(
        "--file", type=Path, help="Start from a model after confirming disclosure"
    )
    chat.add_argument(
        "-o",
        "--output",
        type=Path,
        default=Path("chat-model"),
        help="New project directory for /save",
    )
    add_commands(commands)
    starter = commands.add_parser("scaffold", help="Create a sample project with views")
    starter.add_argument("starter", choices=["service", "layered"])
    starter.add_argument("output", type=Path)
    commands.add_parser("types", help="List available object and relationship kinds")
    describe = commands.add_parser(
        "describe", help="Describe a kind or a resource and its connections"
    )
    describe.add_argument("kind", help="Kind name or object, relation or view")
    describe.add_argument("id", nargs="?")
    describe.add_argument("--file", type=Path, default=DEFAULT_MODEL)
    queries.formats(describe, "yaml")
    model_argument(
        commands.add_parser(
            "init", help="Create an empty project and elements directory"
        )
    )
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
    for name, summary in (
        ("validate", "Check YAML, IDs, relationships and views"),
        ("export", "Print the complete model as JSON"),
        ("view", "Print the selected view and its contents as JSON"),
    ):
        cmd = commands.add_parser(name, help=summary)
        model_argument(cmd)
        cmd.add_argument("--strict", action="store_true")
        if name == "view":
            cmd.add_argument("id")
        if name == "validate":
            cmd.add_argument(
                "--fix",
                action="store_true",
                help="Remove identical repeated view entries",
            )
            cmd.add_argument("--policy", type=Path)
            cmd.add_argument("--json", action="store_true")
        else:
            cmd.add_argument(
                "--with-context",
                action="store_true",
                help="Include definitions for the kinds used in the output",
            )
            cmd.add_argument("--json", action="store_true", help="emit JSON (default)")
    trace = commands.add_parser("impact", help="Trace paths between model records")
    model_argument(trace)
    trace.add_argument("start")
    trace.add_argument("--target")
    trace.add_argument("--kind")
    trace.add_argument("--depth", type=int, default=5)
    trace.add_argument("--limit", type=int, default=100)
    trace.add_argument("--direction", default="downstream")
    trace.set_defaults(with_context=False, strict=False)
    diff = commands.add_parser("diff", help="Compare two YAML models")
    diff.add_argument(
        "file", type=Path, nargs="?", help="Before model (defaults to the active model)"
    )
    diff.add_argument("after", type=Path, nargs="?")
    diff.add_argument("--json", action="store_true")
    for operation in ("import-xml", "export-xml"):
        exchange = commands.add_parser(
            operation,
            help="Import ArchiMate XML into YAML"
            if operation == "import-xml"
            else "Export YAML to ArchiMate XML",
        )
        if operation == "export-xml":
            model_argument(exchange)
        else:
            exchange.add_argument("file", type=Path, help="Input XML document")
        exchange.add_argument("output", type=Path)
    for operation, summary in (
        ("db-init", "Create a SQLite workspace from YAML"),
        ("db-export", "Write a workspace revision to YAML"),
        ("db-history", "Show workspace revisions"),
        ("db-restore", "Restore a workspace revision"),
        ("editor", "Start the MCP workspace editor over stdio"),
    ):
        db = commands.add_parser(operation, help=summary)
        db.add_argument("database", type=Path)
        if operation == "db-init":
            model_argument(db)
        if operation == "db-export":
            db.add_argument("output", type=Path)
            db.add_argument("--revision", type=int)
        if operation == "db-restore":
            db.add_argument("revision", type=int)
            db.add_argument("--expected", type=int, required=True)
    cloud = commands.add_parser(
        "discover-aws", help="Compare a model with EC2 inventory"
    )
    model_argument(cloud)
    cloud.add_argument("--inventory", type=Path)
    cloud.add_argument("--output", type=Path)
    extra.register(commands)
    return parser


def main(argv=None):
    parser = command_parser()
    if argv is None:
        argcomplete.autocomplete(parser)
        argv = sys.argv[1:]
    if not argv:
        if not interactive(sys.stdout):
            parser.print_help()
            return 0
        try:
            model = load(DEFAULT_MODEL) if DEFAULT_MODEL.is_file() else None
            if model is not None and validate(model)["errors"]:
                raise ValueError("Run archiyaml validate to inspect model errors.")
            home(model)
            return 0
        except (OSError, ValueError) as exc:
            diagnostic("Error", exc)
            return 1
    args = parser.parse_args(extra.normalize(argv))
    try:
        if args.command == "chat":
            from .chat import run

            return run(args)
        if args.command == "describe" and args.id:
            args.resource = args.kind
            return queries.inspect(args)
        if args.command == "validate" and args.fix:
            operations.fix(args)
        if args.command == "init" and args.template:
            from .maintenance import initialize

            return initialize(args)
        if args.command == "watch" and args.validate:
            from .maintenance import watch

            return watch(args)
        if args.command == "lint" and args.fix:
            args.strict = False
            operations.fix(args)
        if hasattr(args, "handler"):
            return args.handler(args)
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
            if (
                args.after
                and not args.after.exists()
                and args.after.suffix not in (".yaml", ".yml")
            ):
                from .revisions import snapshot

                snapshots = [snapshot(args.file, str(args.after)), load(args.file)]
                from .scaffold import check

                check(snapshots[1], False, args.file)
            for path in (args.file, args.after) if args.after and not snapshots else ():
                model = load(path)
                report = validate(model, file=path)
                if report["errors"]:
                    raise ValueError("\n".join(report["errors"]))
                snapshots.append(model)
            changes = (
                compare(*snapshots) if snapshots else history.history_diff(args.file)
            )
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
            if interactive(sys.stdout):
                status(
                    f"Created {args.file}",
                    [f"Objects  {directory}/", "Next     archiyaml add --help"],
                )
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
                    diagnostic(level, message)
            if diagnostics["errors"]:
                return 1
            if args.command == "validate":
                title = f"{args.file}: valid"
                if interactive(sys.stderr):
                    status(title, [counts(result)], stream=sys.stderr)
                else:
                    print(title, file=sys.stderr)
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
        write_json(export_json(result), plain=getattr(args, "json", False))
        return 0
    except (EOFError, KeyboardInterrupt):
        diagnostic("Cancelled", "No further changes.")
        return 130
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
        message = f"{getattr(args, 'file', 'catalog')}: {exc}"
        if (
            isinstance(exc, FileNotFoundError)
            and getattr(args, "file", None) == DEFAULT_MODEL
            and not args.file.exists()
        ):
            message += "\nRun archiyaml init here or supply an existing model path."
        diagnostic("Error", message)
        return 1
