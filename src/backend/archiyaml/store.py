"""One project per SQLite file. Immutable snapshots with optimistic concurrency."""

import json
import sqlite3
from contextlib import closing, contextmanager
from pathlib import Path

from . import validate

NAME = "workspace.yaml"


class Conflict(ValueError):
    pass


@contextmanager
def connection(path):
    uri = Path(path).resolve().as_uri()
    with closing(sqlite3.connect(uri + "?mode=rw", uri=True)) as db, db:
        yield db


def encode(model):
    result = validate(model)
    if result["errors"]:
        raise ValueError("\n".join(result["errors"]))
    data = json.dumps(model, ensure_ascii=False, allow_nan=False)
    if len(data.encode()) > 8 * 1024 * 1024:
        raise ValueError("Snapshot exceeds 8 MiB")
    return data


def initialize(path, model):
    data = encode(model)
    path = Path(path)
    path.touch(mode=0o600, exist_ok=False)
    with connection(path) as db:
        db.execute("""CREATE TABLE revisions (
          revision INTEGER PRIMARY KEY,
          created TEXT DEFAULT CURRENT_TIMESTAMP,
          action TEXT NOT NULL,
          data TEXT NOT NULL)""")
        db.execute("INSERT INTO revisions(action,data) VALUES ('import',?)", (data,))


def read(path, revision=None):
    with connection(path) as db:
        row = db.execute(
            "SELECT revision,data FROM revisions ORDER BY revision DESC LIMIT 1"
            if revision is None
            else "SELECT revision,data FROM revisions WHERE revision=?",
            () if revision is None else (revision,),
        ).fetchone()
    if not row:
        raise ValueError("Unknown revision")
    return row[0], json.loads(row[1])


def history(path):
    with connection(path) as db:
        return db.execute(
            "SELECT revision,created,action FROM revisions ORDER BY revision DESC"
        ).fetchall()


def save(path, expected, model, action):
    data = encode(model)
    with connection(path) as db:
        db.execute("BEGIN IMMEDIATE")
        current = db.execute("SELECT max(revision) FROM revisions").fetchone()[0]
        if current != expected:
            raise Conflict("The workspace has changed. Reload and retry your edit.")
        return db.execute(
            "INSERT INTO revisions(action,data) VALUES (?,?)", (action, data)
        ).lastrowid


def layout(path, expected, view_id, bounds, *, actor=None):
    revision, model = read(path)
    if expected != revision:
        raise Conflict("Reload the latest revision before saving.")
    view = next((v for v in model["views"] if v["id"] == view_id), None)
    if (
        not view
        or not isinstance(bounds, dict)
        or set(bounds) != {n["ref"] for n in view["nodes"]}
    ):
        raise ValueError("Supply positions for all nodes in the selected view")
    for item in view["nodes"]:
        item["bounds"] = bounds[item["ref"]]
    return save(
        path, revision, model, (actor + " " if actor else "") + "layout " + view_id
    )


def rename(path, ident, title, expected, apply=False):
    revision, model = read(path)
    if revision != expected:
        raise Conflict("Read the current revision before renaming.")
    record = next((r for r in model["elements"] if r["id"] == ident), None)
    if not record or not title.strip():
        raise ValueError("Provide an existing element ID and nonblank title")
    previous = record.get("name")
    record["name"] = title
    encode(model)
    if apply:
        revision = save(path, revision, model, "MCP rename " + ident)
    return {
        "revision": revision,
        "id": ident,
        "before": previous,
        "after": title,
        "applied": apply,
    }
