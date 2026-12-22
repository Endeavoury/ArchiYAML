"""Directed graph queries on one validated project snapshot."""

from collections import Counter, defaultdict, deque

from . import list_views


def impact(
    model, start, depth=5, direction="downstream", kind=None, target=None, limit=100
):
    if (
        direction not in ("downstream", "upstream", "both")
        or not 1 <= depth <= 20
        or not 1 <= limit <= 500
    ):
        raise ValueError(
            "Choose upstream, downstream or both, depth 1–20 and limit 1–500"
        )
    records = {
        e["id"]: e for section in ("elements", "relationships") for e in model[section]
    }
    for ident in (start, target):
        if ident is not None and ident not in records:
            raise KeyError(f"Unknown ID {ident}")
    views = defaultdict(list)
    for view in model["views"]:
        for edge in view["edges"]:
            views[edge["ref"]].append(view["id"])
    adjacent = defaultdict(list)
    for link in model["relationships"]:
        if kind and link["type"] != kind:
            continue
        a, b = link["source"], link["target"]
        undirected = link["type"] == "Association" and not link.get("directed")
        step = {k: link[k] for k in ("source", "target", "id", "type")}
        step.update(views=views[link["id"]], undirected=undirected)
        if direction != "upstream" or undirected:
            adjacent[a].append((b, step))
        if direction != "downstream" or undirected:
            adjacent[b].append((a, step))
    queue = deque([(start, [])])
    found = {start}
    items = []
    truncated = False
    while queue:
        node, path = queue.popleft()
        if node == target or (node != start and not target):
            items.append(
                {"id": node, "name": records[node].get("name", node), "path": path}
            )
        if node == target:
            truncated = False
            break
        for neighbor, edge in adjacent[node]:
            if neighbor in found:
                continue
            if len(path) >= depth or len(found) > limit:
                truncated = True
                continue
            found.add(neighbor)
            queue.append((neighbor, [*path, edge]))
    return {
        "start": start,
        "direction": direction,
        "items": items,
        "truncated": truncated,
    }


def orphans(model):
    connected = {r[key] for r in model["relationships"] for key in ("source", "target")}
    return [e["id"] for e in model["elements"] if e["id"] not in connected]


def overview(model):
    return {
        "model": model["model"]["id"],
        "views": list_views(model),
        "elements": dict(Counter(e["type"] for e in model["elements"])),
        "relationships": dict(Counter(e["type"] for e in model["relationships"])),
        "orphans": len(orphans(model)),
    }
