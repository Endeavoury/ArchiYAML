"""Per-user CLI configuration. Never load editor commands from a project."""

import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile

CONFIG = (
    Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config"))
    / "archiyaml"
    / "config.json"
)
DEFAULTS = {"editor": "vi", "theme": "auto", "default-file": "architecture.yaml"}


def read():
    return json.loads(CONFIG.read_text()) if CONFIG.exists() else {}


def default_model():
    data = read()
    active = data.get("active")
    return Path(
        data["contexts"][active]
        if active
        else data.get("default-file", "architecture.yaml")
    )


def configure(args):
    data = read()
    contexts = data.setdefault("contexts", {})
    if args.command == "config":
        if args.operation == "list":
            print(json.dumps({**DEFAULTS, **data}, indent=2))
            return 0
        if args.key not in DEFAULTS:
            raise ValueError("Choose editor, theme or default-file")
        if args.operation == "get":
            print(data.get(args.key, DEFAULTS[args.key]))
            return 0
        if not args.value or not args.value.strip():
            raise ValueError("Supply a value")
        if args.key == "theme" and args.value not in ("light", "dark", "auto", "plain"):
            raise ValueError("Choose light, dark, auto or plain")
        data[args.key] = args.value
    elif args.operation == "list":
        for name, path in sorted(contexts.items()):
            print("*" if data.get("active") == name else " ", name, path)
        return 0
    elif args.operation == "clear":
        data.pop("active", None)
    elif not args.name:
        raise ValueError("Supply a context name")
    elif args.operation == "add":
        if not args.path or not args.path.is_file():
            raise ValueError("Supply an existing manifest")
        contexts[args.name] = str(args.path.resolve())
    elif args.name not in contexts:
        raise ValueError("Unknown context. Register one with context add NAME FILE")
    elif args.operation == "use":
        data["active"] = args.name
    else:
        del contexts[args.name]
        if data.get("active") == args.name:
            data.pop("active")
    CONFIG.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    with NamedTemporaryFile(dir=CONFIG.parent, delete=False) as out:
        out.write(json.dumps(data, indent=2).encode())
    Path(out.name).replace(CONFIG)
    print(CONFIG)
    return 0
