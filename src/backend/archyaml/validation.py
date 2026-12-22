from functools import cache

from jsonschema import Draft202012Validator

from .io import DATA, check_json, load
from .review import check_decisions


@cache
def rules():
    table = load(DATA / "rules.yaml")
    if (table["version"], table["archimate"]) != ("rules/v1", "3.2"):
        raise ValueError("Install rules/v1 for ArchiMate 3.2")
    return {(s, r, t): decision for s, r, t, decision, _ in table["rows"]}


@cache
def validator():
    return Draft202012Validator(load(DATA / "model.schema.json"))


def check_rule(source, relationship, target, path, report):
    triple = (source, relationship["type"], target)
    verdict = rules().get(triple)
    if verdict == "allow":
        return
    status = "unchecked" if verdict is None else "forbidden"
    fix = (
        "Verify and add a sourced rule"
        if verdict is None
        else "Change type or endpoints"
    )
    report(
        path,
        relationship["id"],
        f"{status} {' -> '.join(triple)}. {fix}",
        verdict is None,
    )


def validate(data, strict=False, file="<memory>", *, partial=False):
    result = {"errors": [], "warnings": []}

    def report(path, ident, fix, unchecked=False):
        level = "warnings" if unchecked and not strict else "errors"
        result[level].append(f"{file}: {path} (id={ident}): {fix}")

    try:
        check_json(data)
    except (ValueError, RecursionError) as exc:
        report("$", "?", str(exc))
        return result

    schema = validator()
    for error in schema.iter_errors(data):
        current = data
        ident = "?"
        for part in error.absolute_path:
            current = current[part]
            if isinstance(current, dict):
                ident = current.get("id", current.get("ref", ident))
        path = error.json_path
        fix = f"Correct this field. {error.message}"
        if error.validator == "additionalProperties":
            fix = f"Remove unexpected fields or move custom metadata into properties where supported. {error.message}"
        if error.validator == "enum" and "title" in error.schema:
            field = error.schema["title"]
            path = path.removesuffix(".type") + "." + field
            fix = f"Remove {field} from {current}. It applies only to {error.validator_value[0]}"
        report(path, ident, fix)
    if result["errors"]:
        return result

    seen = {}
    for section in ("model", "elements", "relationships", "views"):
        for i, item in enumerate(
            [data[section]] if section == "model" else data[section]
        ):
            path = "$.model" if section == "model" else f"$.{section}[{i}]"
            ident = item["id"]
            if ident in seen:
                report(
                    path + ".id",
                    ident,
                    f"Choose a unique ID, already used at {seen[ident]}",
                )
            seen[ident] = path
    if result["errors"]:
        return result

    if not partial:
        check_decisions(data, report)
    nodes = {n["id"]: n for n in data["elements"]}
    links = {r["id"]: r for r in data["relationships"]}
    junctions = {k: {} for k, n in nodes.items() if n["group"] == "connector"}
    for i, r in enumerate(data["relationships"]):
        path = f"$.relationships[{i}]"
        kind = r["type"]
        types = []
        for field in ("source", "target"):
            ref = r[field]
            if ref in nodes:
                types.append("Junction" if ref in junctions else nodes[ref]["type"])
                if ref in junctions:
                    junctions[ref][r["id"]] = kind
            elif kind == "Association" and ref in links and ref != r["id"]:
                types.append("Relationship")
            else:
                report(
                    path + "." + field,
                    r["id"],
                    f"Replace {ref} with an existing element ID or eligible Association endpoint",
                )
        if types == ["Relationship", "Relationship"]:
            report(
                path, r["id"], "Use an element for at least one Association endpoint"
            )
        elif len(types) == 2:
            check_rule(types[0], r, types[1], path, report)

    for ident, kinds in junctions.items():
        if (not partial and len(kinds) < 2) or len(set(kinds.values())) > 1:
            report(
                seen[ident], ident, "Join at least two relationships of the same type"
            )

    for i, v in enumerate(data["views"]):
        path = f"$.views[{i}]"
        visible = set()
        for section, index in (("nodes", nodes), ("edges", links)):
            for j, item in enumerate(v[section]):
                ref = item["ref"]
                field = f"{path}.{section}[{j}].ref"
                if ref not in index:
                    report(
                        field,
                        v["id"],
                        f"Replace {ref} with an existing {section} reference",
                    )
                elif ref in visible:
                    report(field, v["id"], f"Remove duplicate reference {ref}")
                visible.add(ref)
        for j, item in enumerate(v["edges"]):
            link = links.get(item["ref"])
            if link:
                for field in ("source", "target"):
                    if link[field] not in visible:
                        report(
                            f"{path}.edges[{j}]",
                            v["id"],
                            f"Show {field} {link[field]} or hide {link['id']}",
                        )
    return result
