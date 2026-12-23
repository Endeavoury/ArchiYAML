"""Run from the checkout with PYTHONPATH=src."""

from pathlib import Path

import yaml
from jsonschema import Draft202012Validator
from schema import element, model, project, registry, relationship_snippet, resolved

from archiyaml import export_json, resolve_view
from archiyaml.io import load
from archiyaml.kinds import build_index
from archiyaml.project import load as load_project
from archiyaml.resources import template


def write(path, text):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def generate():
    c = load("src/contract/catalog.yaml")
    Draft202012Validator(registry()).validate(c)
    for name, schema in (
        ("catalog", registry()),
        ("model", model(c)),
        ("project", project(c)),
        ("element", element(c)),
        ("resolved", resolved()),
        ("relationship", relationship_snippet(c)),
    ):
        Draft202012Validator.check_schema(schema)
        write(f"src/contract/{name}.schema.json", export_json(schema))
    index = build_index(c)
    write("src/contract/kinds.json", export_json(index))
    groups = {k: g for g, items in c["elements"].items() for k in items}
    endpoints = [
        {"id": k, "group": groups[t], "type": t, "name": n}
        for k, (t, n) in c["endpoints"].items()
    ]
    doc = [
        "# ArchiMate 3.2 type reference",
        "Generated from [catalog.yaml](../src/contract/catalog.yaml). See the [machine-readable kind index](../src/contract/kinds.json) and [verification notes](sources.md).",
        "Save each element or junction as its own file named `<id>.yaml` in the element directory. Copy relationship list items into `relationships`. Set `metadata.name` to a stable ID and edit `metadata.title` for display. See the [resource guide](resources.md) for field meanings and optional example data.",
        "Relationships point from `spec.source` to `spec.target` by ID. Undirected Association has no semantic order. The examples share these endpoint elements.",
    ]

    def block(items):
        return yaml.safe_dump(items, sort_keys=False, allow_unicode=True)

    doc.extend(
        f"- [{n['name']}](../tests/fixtures/relationship-elements/{n['id']}.yaml)"
        for n in endpoints
    )
    fixture = load("src/contract/base.yaml")
    contents = fixture["spec"]
    contents["elements"] = "relationship-elements"
    for n in endpoints:
        write(f"tests/fixtures/relationship-elements/{n['id']}.yaml", block(n))
    for family in ("elements", "connectors", "relationships"):
        for group, items in c[family].items():
            section = "relationships" if family == "relationships" else "elements"
            doc.append(f"## {group} in `{section}`")
            for kind, (_, *example) in items.items():
                item = template(c, kind)
                context = index[kind]
                purpose = context["definition"].removesuffix(".")
                if section == "relationships":
                    src, dst, *fields = example
                    purpose += f". {c['endpoints'][src][1]} → {c['endpoints'][dst][1]}"
                    for field in fields:
                        spec = c["attributes"][field]
                        purpose += f". `{field}` — {spec['description']}"
                        if "enum" in spec:
                            purpose += (
                                " (" + ", ".join(f"`{v}`" for v in spec["enum"]) + ")"
                            )
                    contents[section].append(item)
                snippet = block([item] if section == "relationships" else item)
                path = f"src/contract/templates/{group}/{kind}.yaml"
                write(path, snippet)
                doc.extend(
                    [
                        f"### [{kind}](../{path})",
                        purpose + ".",
                        f"{context['question']} Compare [`{context['contrast']}`](#{context['contrast'].lower()}). See N221, p. {context['source']['page']}.",
                        f"```yaml\n{snippet}```",
                    ]
                )
    write("tests/fixtures/relationships.yaml", block(fixture))
    write("docs/reference.md", "\n\n".join(doc) + "\n")
    orders = load_project("tests/fixtures/orders.yaml")
    write("tests/fixtures/orders.json", export_json(orders))
    write("tests/fixtures/overview.json", export_json(resolve_view(orders, "overview")))


if __name__ == "__main__":
    generate()
