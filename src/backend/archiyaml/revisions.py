"""Read Git snapshots without checking out files or running repository scripts."""

import html
import json
import shlex
import subprocess
from pathlib import Path

from . import load
from .history import files_for
from .io import parse_yaml
from .project import expand_project
from .review import compare
from .scaffold import check


def git(*args):
    result = subprocess.run(["git", *args], capture_output=True, check=False)
    if result.returncode:
        raise ValueError(
            result.stderr.decode(errors="replace").strip() or "Git command failed"
        )
    return result.stdout


def location(path):
    root = Path(git("rev-parse", "--show-toplevel").decode().rstrip("\n"))
    return root, path.absolute().relative_to(root)


def snapshot(path, revision):
    _root, rel = location(path)
    tree = (
        git("rev-parse", "--verify", "--end-of-options", revision + "^{tree}")
        .decode()
        .strip()
    )
    entries = {}
    for row in git("ls-tree", "-rz", "--full-tree", tree).split(b"\0"):
        if not row:
            continue
        info, name = row.split(b"\t", 1)
        mode, kind, oid = info.split()
        if kind == b"blob" and mode.startswith(b"100"):
            entries[Path(name.decode(errors="surrogateescape"))] = oid.decode()

    def read(file):
        if file not in entries:
            raise ValueError(f"{revision}: no regular file {file}")
        return parse_yaml(git("cat-file", "blob", entries[file]), file)

    model = expand_project(
        rel,
        read(rel),
        read,
        lambda folder: [
            p for p in entries if p.parent == folder and p.suffix == ".yaml"
        ],
    )
    check(model, False, path)
    return model


def run(args):
    path = args.file
    _root, rel = location(path)
    if args.command == "git":
        if args.operation == "check-index":
            check(snapshot(path, git("write-tree").decode().strip()), True, path)
        else:
            hooks = Path(git("rev-parse", "--git-path", "hooks").decode().strip())
            hooks.mkdir(exist_ok=True, parents=True)
            hook = hooks / "pre-commit"
            with hook.open("x") as stream:
                stream.write(
                    "#!/bin/sh\nexec archiyaml git check-index --file "
                    + shlex.quote("./" + rel.as_posix())
                    + "\n"
                )
            hook.chmod(0o755)
            print(hook)
        return 0
    if args.command == "blame":
        model, files = files_for(path)
        matches = [p for p in files if p != path and p.stem == args.id]
        if not any(
            x["id"] == args.id
            for section in ("elements", "relationships", "views")
            for x in model[section]
        ):
            raise ValueError("Unknown ID")
        target = matches[0] if matches else path
        text = git("blame", "--", str(target)).decode(errors="replace")
        for line in text.splitlines():
            if matches or args.id in line:
                print(line)
        return 0
    before = snapshot(path, args.since)
    after = load(path)
    check(after, False, path)
    changes = compare(before, after)
    if args.format == "json":
        print(json.dumps(changes, indent=2, ensure_ascii=False))
    else:
        print(f"## Architecture changes ({len(changes)})")
        for item in changes:
            text = " · ".join(
                str(item.get(k, "")) for k in ("change", "section", "id", "field")
            ).strip(" ·")
            print("- " + html.escape(text))
    return 0
