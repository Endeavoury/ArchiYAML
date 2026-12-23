"""Read a JSON-compatible subset of YAML."""

import json
import math
from pathlib import Path

import yaml

DATA = Path(__file__).parent
if not (DATA / "catalog.yaml").exists():
    DATA = DATA.parents[1] / "contract"  # source checkout


class Loader(yaml.SafeLoader):
    def compose_node(self, parent, index):
        event = self.peek_event()
        if isinstance(event, yaml.AliasEvent) or getattr(event, "tag", None):
            raise ValueError(
                f"line {event.start_mark.line + 1}: replace aliases and explicit tags with plain data"
            )
        return super().compose_node(parent, index)

    def construct_mapping(self, node, deep=False):
        seen = set()
        for key, _ in node.value:
            value = self.construct_object(key)
            if not isinstance(value, str) or value in seen:
                raise ValueError(
                    f"line {key.start_mark.line + 1}: duplicate or non-string key {value!r}. Use unique string keys"
                )
            seen.add(value)
        return super().construct_mapping(node, deep)


def check_json(value, path="$", active=None):
    if active is None:
        active = set()
    if type(value) in (dict, list):
        if id(value) in active:
            raise ValueError(f"{path}: remove cyclic alias")
        active.add(id(value))
        for key, item in value.items() if isinstance(value, dict) else enumerate(value):
            if isinstance(value, dict) and type(key) is not str:
                raise ValueError(f"{path}: use string keys")
            check_json(item, f"{path}.{key}", active)
        active.remove(id(value))
    elif type(value) not in (str, int, bool, type(None)) and not (
        type(value) is float and math.isfinite(value)
    ):
        raise ValueError(f"{path}: use a finite JSON value or quote the scalar")


def load(path):
    return parse_yaml(Path(path).read_bytes(), path)


def parse_yaml(raw, path, loader=Loader):
    """Apply the same YAML and JSON checks to disk and workspace inputs."""
    try:
        data = yaml.load(raw.decode("utf-8"), Loader=loader)
        check_json(data)
        return data
    except (ValueError, yaml.YAMLError, RecursionError, OverflowError) as exc:
        raise ValueError(f"{path}: $: fix YAML: {exc}") from exc


def dump(data):
    return json.dumps(data, sort_keys=True, indent=2, allow_nan=False) + "\n"
