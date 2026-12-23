"""Reversible file edits and named snapshots outside the model directory."""

import hashlib
import json
import os
import sqlite3
from contextlib import closing, contextmanager
from pathlib import Path

from . import load
from .io import parse_yaml


@contextmanager
def journal(path):
    folder = (
        Path(os.environ.get("XDG_STATE_HOME", Path.home() / ".local/state"))
        / "archiyaml"
    )
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    name = hashlib.sha256(os.fsencode(path.resolve())).hexdigest()
    with closing(sqlite3.connect(folder / (name + ".sqlite"))) as db, db:
        db.execute(
            "CREATE TABLE IF NOT EXISTS edits(id INTEGER PRIMARY KEY, created TEXT DEFAULT CURRENT_TIMESTAMP, old TEXT, new TEXT, applied INTEGER DEFAULT 1)"
        )
        db.execute(
            "CREATE TABLE IF NOT EXISTS snapshots(name TEXT PRIMARY KEY, files TEXT)"
        )
        db.execute("BEGIN IMMEDIATE")
        yield db


def encode(path, files):
    return json.dumps(
        {
            str(p.relative_to(path.parent)): None if v is None else v.decode()
            for p, v in files.items()
        }
    )


def decode(path, text):
    files = {}
    for key, value in json.loads(text).items():
        name = Path(key)
        target = path.parent / name
        if target != path and (
            name.is_absolute()
            or len(name.parts) != 2
            or ".." in name.parts
            or name.suffix != ".yaml"
            or target.parent.is_symlink()
        ):
            raise ValueError("Invalid history path")
        files[target] = None if value is None else value.encode()
    return files


def record(db, path, originals, changes):
    before = {p: originals.get(p) for p in changes}
    db.execute("DELETE FROM edits WHERE applied=0")
    db.execute(
        "INSERT INTO edits(old,new) VALUES (?,?)",
        (encode(path, before), encode(path, changes)),
    )


def previous(db, path, redo=False):
    row = db.execute(
        "SELECT id,old,new FROM edits WHERE applied=0 ORDER BY id LIMIT 1"
        if redo
        else "SELECT id,old,new FROM edits WHERE applied=1 ORDER BY id DESC LIMIT 1"
    ).fetchone()
    if not row:
        raise ValueError("No matching history entry")
    i, a, b = row
    return i, decode(path, b if redo else a), decode(path, a if redo else b)


def files_for(path):
    files = {}

    def read(p):
        files[p] = p.read_bytes()
        return parse_yaml(files[p], p)

    model = load(path, reader=read)
    return model, files


def history_diff(path):
    from .editing import validate_changes
    from .review import compare

    current, files = files_for(path)
    with journal(path) as db:
        _, before, _ = previous(db, path)
    return compare(validate_changes(path, files, before, False), current)


def run(args):
    from .editing import save_changes, validate_changes

    path = args.file
    if path.is_symlink():
        raise ValueError("Choose a regular manifest")
    with journal(path) as db:
        if args.command == "history":
            for i, created, changes, applied in db.execute(
                "SELECT id,created,new,applied FROM edits ORDER BY id DESC"
            ):
                print(
                    i,
                    created,
                    "applied" if applied else "undone",
                    ", ".join(json.loads(changes)),
                )
            return 0
        _, current = files_for(path)
        if args.command == "snapshot":
            if args.operation == "list":
                for (name,) in db.execute("SELECT name FROM snapshots ORDER BY name"):
                    print(name)
                return 0
            if not args.name:
                raise ValueError("Supply a snapshot name")
            if args.operation == "create":
                db.execute(
                    "INSERT INTO snapshots VALUES (?,?)",
                    (args.name, encode(path, current)),
                )
                print("Created", args.name)
                return 0
            row = db.execute(
                "SELECT files FROM snapshots WHERE name=?", (args.name,)
            ).fetchone()
            if not row:
                raise ValueError("Unknown snapshot")
            saved = decode(path, row[0])
            changes = {
                p: saved.get(p)
                for p in current.keys() | saved.keys()
                if saved.get(p) != current.get(p)
            }
            if changes:
                record(db, path, current, changes)
        else:
            redo = args.command == "redo"
            i, changes, expected = previous(db, path, redo)
            if any(current.get(p) != v for p, v in expected.items()):
                raise ValueError(
                    "Files changed outside this edit. Save a snapshot before restoring."
                )
            db.execute("UPDATE edits SET applied=? WHERE id=?", (int(redo), i))
        validate_changes(path, current, changes, False)
        save_changes(current, changes, remember=False)
        print(args.command, *map(str, changes))
    return 0
