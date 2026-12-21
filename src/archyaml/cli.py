import argparse
import sys
from pathlib import Path

from . import export_json, list_types, load, resolve_view, validate
from .io import DATA


def main():
    parser = argparse.ArgumentParser(prog="archyaml")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("types")
    commands.add_parser("init").add_argument("file", type=Path)
    for name in ("validate", "export", "view"):
        cmd = commands.add_parser(name)
        cmd.add_argument("file", type=Path)
        cmd.add_argument("--strict", action="store_true")
        if name == "view":
            cmd.add_argument("id")
        if name != "validate":
            cmd.add_argument("--json", action="store_true", help="emit JSON (default)")
    args = parser.parse_args()
    try:
        if args.command == "init":
            content = (DATA / "base.yaml").read_bytes()
            directory = args.file.parent / "elements"
            if directory.is_symlink():
                raise ValueError(f"{directory}: use a directory without symlinks")
            directory.mkdir(exist_ok=True)
            with args.file.open("xb") as out:
                out.write(content)
            return 0
        if args.command == "types":
            result = list_types()
        else:
            selected = getattr(args, "id", None)
            result = load(args.file, view=selected)
            diagnostics = validate(
                result, args.strict, args.file, partial=selected is not None
            )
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
        sys.stdout.write(export_json(result))
        return 0
    except (OSError, ValueError, KeyError) as exc:
        print(f"{getattr(args, 'file', 'catalog')}: {exc}", file=sys.stderr)
        return 1
