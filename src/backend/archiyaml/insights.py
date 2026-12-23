"""Structural checks and reports on normalized models."""

import json
from collections import defaultdict

from . import load
from .scaffold import check


def structure(model):
    """Strongly connected directed groups and undirected articulation vertices."""
    forward, reverse, both = (defaultdict(set) for _ in range(3))
    vertices = {x["id"] for x in model["elements"]}
    for edge in model["relationships"]:
        a, b = edge["source"], edge["target"]
        vertices.update([a, b])
        both[a].add(b)
        both[b].add(a)
        if edge["type"] != "Association" or edge.get("directed"):
            forward[a].add(b)
            reverse[b].add(a)
    order = []
    seen = set()
    for root in sorted(vertices):
        if root in seen:
            continue
        seen.add(root)
        stack = [(root, iter(forward[root]))]
        while stack:
            node, it = stack[-1]
            child = next(it, None)
            if child is None:
                order.append(node)
                stack.pop()
            elif child not in seen:
                seen.add(child)
                stack.append((child, iter(forward[child])))
    groups = []
    seen.clear()
    for root in reversed(order):
        if root in seen:
            continue
        group = {root}
        pending = [root]
        while pending:
            node = pending.pop()
            for child in reverse[node] - seen - group:
                group.add(child)
                pending.append(child)
        seen.update(group)
        if len(group) > 1 or root in forward[root]:
            groups.append(sorted(group))
    low, depth, parent, cuts = {}, {}, {}, set()
    for root in vertices:
        if root in depth:
            continue
        depth[root] = low[root] = 0
        children = 0
        stack = [(root, iter(both[root]))]
        while stack:
            node, it = stack[-1]
            child = next(it, None)
            if child is None:
                stack.pop()
                if node != root:
                    p = parent[node]
                    low[p] = min(low[p], low[node])
                    if p != root and low[node] >= depth[p]:
                        cuts.add(p)
            elif child not in depth:
                if node == root:
                    children += 1
                parent[child] = node
                depth[child] = low[child] = depth[node] + 1
                stack.append((child, iter(both[child])))
            elif child != parent.get(node):
                low[node] = min(low[node], depth[child])
        if children > 1:
            cuts.add(root)
    return {"cycles": sorted(groups), "potentialSinglePointsOfFailure": sorted(cuts)}


def run(args):
    model = load(args.file)
    check(model, False, args.file)
    if args.command == "explain":
        from .kinds import describe_kind

        node = next(
            (
                x
                for x in model["elements"] + model["relationships"]
                if x["id"] == args.id
            ),
            None,
        )
        if node is None:
            raise ValueError("Unknown ID")
        print(node.get("name", args.id), "·", node["type"])
        print(describe_kind(node["type"])["definition"])
        if node.get("description"):
            print(node["description"])
        for e in model["relationships"]:
            if args.id in (e["id"], e["source"], e["target"]):
                print(e["source"], "—", e["type"], "→", e["target"])
        print(
            "Views:",
            ", ".join(
                v["id"]
                for v in model["views"]
                if any(r["ref"] == args.id for r in v["nodes"] + v["edges"])
            )
            or "none",
        )
        return 0
    data = structure(model)
    if args.format == "json":
        print(json.dumps(data, indent=2))
    else:
        for name, values in data.items():
            print(name, json.dumps(values))
    return 0
