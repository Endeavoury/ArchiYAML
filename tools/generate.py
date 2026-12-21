"""Run from the checkout with PYTHONPATH=src."""

import re
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator
from schema import model, registry, resolved

from archyaml import export_json, load, resolve_view


def write(path, text):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def generate():
    c = load("catalog.yaml")
    Draft202012Validator(registry()).validate(c)
    for name, schema in (
        ("catalog", registry()),
        ("model", model(c)),
        ("resolved", resolved()),
    ):
        Draft202012Validator.check_schema(schema)
        write(f"{name}.schema.json", export_json(schema))
    groups = {k: g for g, items in c["elements"].items() for k in items}
    endpoints = [
        {"id": k, "group": groups[t], "type": t, "name": n}
        for k, (t, n) in c["endpoints"].items()
    ]
    doc = [
        "# ArchiMate 3.2 type reference",
        "Generated from [catalog.yaml](../catalog.yaml). See [verification notes](sources.md).",
        "Copy each list item into the indicated array. Give each concept a unique stable `id`. Keep the listed `type` and organizational `group`. Set `name` to a display label (optional on links and junctions). Add optional `description` text and a `properties` object for custom data.",
        "Relationships point from `source` to `target` by ID. Undirected Association has no semantic order. The examples share these endpoint elements.",
    ]

    def block(items):
        return yaml.safe_dump(items, sort_keys=False, allow_unicode=True)

    doc.append(f"```yaml\n{block({'elements': endpoints})}```")
    fixture = load("base.yaml")
    fixture["elements"] = endpoints
    for family in ("elements", "connectors", "relationships"):
        for group, items in c[family].items():
            section = "relationships" if family == "relationships" else "elements"
            doc.append(f"## {group} in `{section}`")
            for kind, (purpose, *example) in items.items():
                ident = re.sub(r"(?<!^)([A-Z])", r"-\1", kind).lower()
                item = {"id": ident, "type": kind}
                if section == "relationships":
                    src, dst, *fields = example
                    item.update(source=src, target=dst)
                    purpose += f". {c['endpoints'][src][1]} → {c['endpoints'][dst][1]}"
                    for field in fields:
                        spec = c["attributes"][field]
                        item[field] = spec["example"]
                        purpose += f". `{field}` — {spec['description']}"
                        if "enum" in spec:
                            purpose += (
                                " (" + ", ".join(f"`{v}`" for v in spec["enum"]) + ")"
                            )
                    fixture[section].append(item)
                else:
                    item.update(group=group, name=example[0])
                snippet = block([item])
                path = f"templates/{group}/{kind}.yaml"
                write(path, snippet)
                doc.extend(
                    [
                        f"### [{kind}](../{path})",
                        purpose + ".",
                        f"```yaml\n{snippet}```",
                    ]
                )
    write("examples/relationships.yaml", block(fixture))
    write("docs/reference.md", "\n\n".join(doc) + "\n")
    orders = load("examples/orders.yaml")
    write("examples/orders.json", export_json(orders))
    write("examples/overview.json", export_json(resolve_view(orders, "overview")))


if __name__ == "__main__":
    generate()
