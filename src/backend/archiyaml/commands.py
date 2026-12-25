"""CLI commands for inspecting and maintaining local projects."""

from pathlib import Path

import argcomplete

from . import (
    history,
    interactive,
    list_types,
    load,
    operations,
    preferences,
    preview,
    queries,
)
from .editing import RESOURCES
from .terminal import DEFAULT_MODEL

ALIASES = {"ls": "list", "rm": "delete"}
SHORT = {"obj": "object", "rel": "relation"}


def normalize(argv):
    args = list(argv)
    if not args:
        return args
    args[0] = ALIASES.get(args[0], args[0])
    if len(args) > 1 and args[0] in (
        "list",
        "add",
        "get",
        "describe",
        "edit",
        "delete",
        "rename",
        "clone",
        "move",
    ):
        args[1] = SHORT.get(args[1], args[1])
    if (
        args[0] == "view"
        and len(args) > 2
        and args[2] in ("add", "remove", "layout", "preview")
        and not args[1].endswith((".yaml", ".yml"))
    ):
        args[0] = "view-action"
        if len(args) > 3:
            args[3] = SHORT.get(args[3], args[3])
    return args


def completion(args):
    print(argcomplete.shellcode(["archiyaml"], shell=args.shell))
    return 0


def complete(commands):
    def ids(parsed_args, **kwargs):
        path = getattr(parsed_args, "explicit", None) or getattr(
            parsed_args, "file", DEFAULT_MODEL
        )
        try:
            model = load(path)
            return [
                r["id"]
                for section in ("elements", "relationships", "views")
                for r in model[section]
            ]
        except (OSError, ValueError, TypeError, KeyError):
            return []

    def kinds(**kwargs):
        return list(list_types()["semantics"])

    for cmd in commands.choices.values():
        for action in cmd._actions:
            if action.dest in ("id", "source", "target", "start", "view", "objects"):
                action.completer = ids
            elif action.dest == "kind":
                action.completer = kinds


def register(commands):
    def new(name, summary, handler, *, model=True, write=False):
        cmd = commands.add_parser(name, help=summary, description=summary)
        cmd.set_defaults(handler=handler)
        if model:
            cmd.add_argument(
                "--file", type=Path, default=DEFAULT_MODEL, help="Model path"
            )
        if write:
            cmd.add_argument("--dry-run", action="store_true")
            cmd.add_argument("--strict", action="store_true")
        return cmd

    cmd = new("get", "Show one object, relation or view", queries.inspect)
    cmd.add_argument("resource", choices=RESOURCES)
    cmd.add_argument("id")
    queries.formats(cmd, "yaml")
    cmd = new("search", "Find records by text, type or metadata", queries.inspect)
    cmd.add_argument("query")
    queries.filters(cmd)
    for name in ("neighbors", "tree", "path", "dependencies"):
        cmd = new(
            name,
            {
                "neighbors": "List directly connected records",
                "tree": "Explore incoming and outgoing links",
                "path": "Find a shortest relationship path",
                "dependencies": "Follow upstream dependencies",
            }[name],
            queries.inspect,
        )
        cmd.add_argument("id")
        if name == "neighbors":
            queries.formats(cmd)
            continue
        if name == "path":
            cmd.add_argument("target")
        cmd.add_argument("--depth", type=int, default=20 if name == "path" else 5)
        cmd.add_argument("--limit", type=int, default=500)
        cmd.add_argument(
            "--direction",
            choices=("upstream", "downstream", "both"),
            default="upstream" if name == "dependencies" else "both",
        )
        cmd.add_argument("--json", action="store_true")
    for name, description in (
        ("stats", "Show model counts and view coverage"),
        ("doctor", "Report model quality and missing metadata"),
        ("lint", "Fail on unresolved quality findings"),
        ("orphans", "Find disconnected objects"),
        ("duplicates", "Find matching kinds and titles"),
    ):
        cmd = new(name, description, queries.inspect)
        cmd.add_argument("--json", action="store_true")
    for name, summary in (
        ("rename", "Change a stable ID and update references"),
        ("clone", "Copy a record under a new ID"),
        ("move", "Change an object's group within the catalog rules"),
    ):
        cmd = new(name, summary, operations.modify, write=True)
        cmd.add_argument("resource", choices=RESOURCES)
        cmd.add_argument("id")
        if name == "move":
            cmd.add_argument("--group", required=True)
            cmd.add_argument("--kind", help="Compatible kind in the destination group")
        else:
            cmd.add_argument("new")
    for name, summary in (
        ("set", "Set a metadata field or properties.KEY"),
        ("unset", "Remove a metadata field or property"),
        ("tag", "Attach a metadata tag"),
        ("label", "Attach a KEY=VALUE metadata label"),
    ):
        cmd = new(name, summary, operations.modify, write=True)
        cmd.add_argument("id")
        cmd.add_argument("field")
        if name == "set":
            cmd.add_argument("value")
            cmd.add_argument(
                "--json-value", action="store_true", help="Parse VALUE as typed JSON"
            )
    cmd = new(
        "view-action",
        "Manage a view with view ID add/remove/layout/preview",
        operations.view_action,
        write=True,
    )
    cmd.add_argument("id")
    cmd.add_argument("operation", choices=("add", "remove", "layout", "preview"))
    cmd.add_argument("members", nargs="*")
    cmd.add_argument("--direction", choices=("LR", "RL", "TB", "BT"))
    for name, summary in (
        ("history", "List reversible YAML changes"),
        ("undo", "Undo the last YAML change"),
        ("redo", "Reapply the last undone change"),
        ("snapshot", "Create, list or restore named copies of the model"),
    ):
        cmd = new(name, summary, history.run)
        if name == "snapshot":
            cmd.add_argument("operation", choices=("create", "restore", "list"))
            cmd.add_argument("name", nargs="?")
    cmd = new(
        "context",
        "Switch between named model paths",
        preferences.configure,
        model=False,
    )
    cmd.add_argument("operation", choices=("list", "add", "use", "remove", "clear"))
    cmd.add_argument("name", nargs="?")
    cmd.add_argument("path", type=Path, nargs="?")
    cmd = new(
        "config",
        "Configure editor, theme and default-file",
        preferences.configure,
        model=False,
    )
    cmd.add_argument("operation", choices=("list", "get", "set"))
    cmd.add_argument("key", nargs="?")
    cmd.add_argument("value", nargs="?")
    cmd = new("completion", "Generate shell completion code", completion, model=False)
    cmd.add_argument("shell", choices=("bash", "zsh", "fish"))
    new("ui", "Browse and edit records in a full-screen terminal", interactive.ui)
    for name, summary in (
        ("serve", "Serve the selected project on localhost"),
        ("open", "Serve and open a project in your browser"),
        ("watch", "Serve and reload when YAML changes"),
    ):
        cmd = new(name, summary, preview.serve)
        cmd.add_argument("--port", type=int, default=8081)
        cmd.add_argument("--view")
        cmd.add_argument("--browser", action="store_true")
    for name in ("add", "edit", "delete", "list"):
        commands.choices[name].add_argument(
            "--file", dest="explicit", type=Path, help="Explicit manifest path"
        )
    from .workbench import register as tools

    tools(new, commands)
    complete(commands)
