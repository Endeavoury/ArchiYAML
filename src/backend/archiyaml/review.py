"""Semantic review of normalized snapshots and linked decisions."""


def decisions(model, ident):
    return [
        d
        for d in model["model"].get("properties", {}).get("archiyaml.decisions", [])
        if ident in d["refs"]
    ]


def check_decisions(model, report):
    records = {e["id"] for e in model["elements"] + model["relationships"]}
    items = model["model"].get("properties", {}).get("archiyaml.decisions", [])
    path = "$.model.properties.archiyaml.decisions"
    if not isinstance(items, list):
        report(path, model["model"]["id"], "Provide an array of decisions")
        return
    seen = set()
    for i, item in enumerate(items):
        location = f"{path}[{i}]"
        if (
            not isinstance(item, dict)
            or not all(
                isinstance(item.get(k), str) and item[k].strip()
                for k in ("id", "title", "status", "url")
            )
            or not item["url"].startswith("https://")
            or not isinstance(item.get("refs"), list)
            or not item["refs"]
        ):
            report(
                location,
                model["model"]["id"],
                "Supply id, title, status, HTTPS url and non-empty refs for each decision",
            )
            continue
        if item["id"] in seen:
            report(location, item["id"], "Use a unique decision ID")
        seen.add(item["id"])
        for ref in item["refs"]:
            if not isinstance(ref, str) or ref not in records:
                report(
                    location,
                    item["id"],
                    f"Replace missing decision reference {ref} with an element or relationship ID",
                )


def compare(before, after):
    changes = []
    for section in ("model", "elements", "relationships", "views"):

        def index(model, section=section):
            items = [model[section]] if section == "model" else model[section]
            return {r["id"]: r for r in items}

        old, new = index(before), index(after)
        for ident in sorted(old.keys() | new.keys()):
            base = {"section": section, "id": ident}
            if ident not in old or ident not in new:
                changes.append(
                    {
                        **base,
                        "change": "added" if ident in new else "removed",
                        "record": new.get(ident, old.get(ident)),
                    }
                )
                continue
            left, right = old[ident], new[ident]
            for field in sorted(left.keys() | right.keys()):
                if field in left and field in right and left[field] == right[field]:
                    continue
                a, b = left.get(field), right.get(field)
                category = {
                    "name": "rename",
                    "source": "endpoint",
                    "target": "endpoint",
                    "style": "layout",
                    "direction": "layout",
                }.get(field, "property")
                if section == "views" and field in ("nodes", "edges"):
                    a, b = ({r["ref"]: r for r in entries} for entries in (a, b))
                    if a == b:
                        continue
                    category = "membership" if a.keys() != b.keys() else "layout"
                changes.append(
                    {
                        **base,
                        "field": field,
                        "change": category,
                        "before": a,
                        "after": b,
                    }
                )
    return changes
