"""One project lookup and validation policy for REST and MCP."""

import os
import sqlite3
import stat
from pathlib import PurePosixPath

from werkzeug.exceptions import NotFound, ServiceUnavailable, UnprocessableEntity

from archiyaml import load, store, validate
from archiyaml.io import Loader, parse_yaml
from archiyaml.project import expand_project


class WorkspaceLoader(Loader):
    depth = 0

    def compose_node(self, parent, index):
        if self.depth >= 64:
            raise ValueError("YAML nesting exceeds 64 levels")
        self.depth += 1
        try:
            return super().compose_node(parent, index)
        finally:
            self.depth -= 1


class WorkspaceReader:
    """Bound each API snapshot and reject symlinks even if files change during reads."""

    def __init__(self, root):
        self.root = root
        self.remaining = 8 * 1024 * 1024
        self.count = 0

    def __call__(self, path):
        relative = path.relative_to(self.root)
        if (
            len(relative.parts) not in (1, 2)
            or ".." in relative.parts
            or relative.suffix not in {".yaml", ".yml"}
        ):
            raise ValueError("Choose a local YAML file")
        self.count += 1
        if self.count > 1000:
            raise ValueError("Project exceeds 1,000 YAML files")
        flags = os.O_RDONLY | os.O_NOFOLLOW
        directory = os.open(self.root, flags | os.O_DIRECTORY)
        try:
            if len(relative.parts) == 2:
                child = os.open(
                    relative.parts[0], flags | os.O_DIRECTORY, dir_fd=directory
                )
                os.close(directory)
                directory = child
            fd = os.open(relative.name, flags | os.O_NONBLOCK, dir_fd=directory)
        finally:
            os.close(directory)
        with os.fdopen(fd, "rb") as stream:
            if not stat.S_ISREG(os.fstat(fd).st_mode):
                raise ValueError("Choose a regular file")
            raw = stream.read(self.remaining + 1)
        self.remaining -= len(raw)
        if self.remaining < 0:
            raise ValueError("Project exceeds 8 MiB")
        return parse_yaml(raw, relative, WorkspaceLoader)


def filenames(root):
    try:
        names = sorted(
            p.name
            for p in root.iterdir()
            if p.suffix in {".yaml", ".yml"}
            and not p.is_symlink()
            and p.is_file()
            and "\\" not in p.name
        )
        if os.getenv("ARCHIYAML_DB"):
            if store.NAME in names:
                raise ServiceUnavailable(
                    "Rename the mounted workspace.yaml to enable database storage."
                )
            names.append(store.NAME)
        return names
    except OSError:
        raise ServiceUnavailable("The model directory is unavailable.") from None


def inspect_project(root, name, strict=False):
    if name not in filenames(root):
        raise NotFound("Select a top-level YAML project from list_projects.")
    try:
        if name == store.NAME and os.getenv("ARCHIYAML_DB"):
            try:
                _, model = store.read(os.environ["ARCHIYAML_DB"])
            except sqlite3.Error:
                raise ServiceUnavailable(
                    "Check the configured workspace database."
                ) from None
        else:
            model = load(root / name, reader=WorkspaceReader(root))
        report = validate(model, file=name, strict=strict)
    except (ValueError, OSError, RecursionError) as exc:
        return None, {"errors": [str(exc).replace(f"{root}/", "")], "warnings": []}
    return model, report


def validated_project(root, name):
    model, report = inspect_project(root, name)
    return checked_model(model, report)


def uploaded_project(files, name):
    """Resolve uploaded names only against this request's in-memory YAML files."""
    if not isinstance(name, str) or "/" in name or name not in files:
        raise NotFound("Select a top-level YAML project from the uploaded files.")

    def read(path):
        if str(path) not in files:
            raise ValueError(f"{path}: missing uploaded file")
        return parse_yaml(files[str(path)].encode("utf-8"), path, WorkspaceLoader)

    def children(directory):
        return (
            child
            for child in map(PurePosixPath, files)
            if child.parent == directory and child.suffix == ".yaml"
        )

    try:
        path = PurePosixPath(name)
        model = expand_project(path, read(path), read, children)
        report = validate(model, file=name)
    except (ValueError, RecursionError) as exc:
        raise UnprocessableEntity(str(exc)) from None
    return checked_model(model, report)


def checked_model(model, report):
    if report["errors"]:
        raise UnprocessableEntity("\n".join(report["errors"][:8]))
    return model, report["warnings"]
