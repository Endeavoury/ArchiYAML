"""Structural checks and reports on normalized models."""

import html
import json
import re
import sys
from collections import defaultdict

from rich.console import Console
from rich.table import Table

from . import list_types, load
from .analysis import impact
from .io import load as read_yaml
from .quality import quality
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


def diagram(model, args):
    nodes = model["elements"]
    if args.focus:
        around = impact(
            model, args.focus, depth=args.depth, direction="both", limit=500
        )
        ids = {args.focus, *[x["id"] for x in around["items"]]}
        nodes = [n for n in nodes if n["id"] in ids]
        if around["truncated"]:
            print("Focus traversal limited by depth or record count", file=sys.stderr)
    if args.viewpoint:
        matches = [
            v for v in model["views"] if args.viewpoint in (v.get("viewpoint"), v["id"])
        ]
        if matches:
            visible = {x["ref"] for v in matches for x in v["nodes"]}
            nodes = [n for n in nodes if n["id"] in visible]
        elif args.viewpoint in list_types()["elements"]:
            args.layer = args.viewpoint
        else:
            raise ValueError("Choose a view ID, viewpoint or layer")
    if args.layer:
        nodes = [n for n in nodes if n["group"] == args.layer]
    if not nodes:
        raise ValueError("No matching elements")
    index = {x["id"]: f"n{i}" for i, x in enumerate(nodes)}
    edges = [
        e
        for e in model["relationships"]
        if e["source"] in index and e["target"] in index
    ]
    if args.format == "json":
        return json.dumps(
            {"elements": nodes, "relationships": edges}, ensure_ascii=False, indent=2
        )
    lines = ["flowchart " + args.direction]
    for n in nodes:
        label = re.sub(r"[^\w .-]", lambda m: f"#{ord(m[0])};", n.get("name", n["id"]))
        lines.append(f'  {index[n["id"]]}["{label}"]')
    for e in edges:
        arrow = "---" if e["type"] == "Association" and not e.get("directed") else "-->"
        lines.append(
            f"  {index[e['source']]} {arrow}|{e['type']}| {index[e['target']]}"
        )
    return "\n".join(lines)


def audit(model, warnings, policy=None):
    info = quality(model, warnings, policy)
    elements = model["elements"]
    info["naming"] = [
        e["id"]
        for e in elements
        if not e.get("name", "").strip() or not re.fullmatch("[a-z][a-z0-9-]*", e["id"])
    ]
    info["warnings"] = warnings

    def pct(missing, total):
        return round(100 * max(0, total - len(set(missing))) / total) if total else 0

    scores = {
        name: pct(info[field], len(elements))
        for name, field in [
            ("Documentation", "missingDescription"),
            ("Ownership", "missingOwner"),
            ("Connections", "orphans"),
            ("Naming", "naming"),
        ]
    }
    scores["Validation"] = round(100 / (1 + len(warnings) + len(info["violations"])))
    return {
        "score": round(sum(scores.values()) / len(scores)) if elements else 0,
        "categories": scores,
        **info,
        **structure(model),
    }


def run(args):
    model = load(args.file)
    warnings = check(model, False, args.file)
    if args.command == "diagram":
        print(diagram(model, args))
        return 0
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
    policy = read_yaml(args.policy) if args.policy else None
    data = (
        structure(model) if args.command == "cycles" else audit(model, warnings, policy)
    )
    if args.command == "policy":
        data = {"violations": data["violations"]}
    if args.command == "score":
        data = {k: data[k] for k in ("score", "categories")}
    if args.format == "json":
        print(json.dumps(data, ensure_ascii=False, indent=2))
    elif args.format == "html":
        print(
            '<!doctype html><meta charset="utf-8"><title>ArchiYAML audit</title><style>body{font:16px system-ui;margin:4% auto;max-width:62rem;background:#f6f7fc;color:#21314a}section{padding:1rem;background:white;border-left:4px solid #5542d4;margin:1rem}pre{white-space:pre-wrap;overflow-wrap:anywhere}</style><h1>'
            + html.escape(model["model"]["name"])
            + "</h1>"
        )
        for k, v in data.items():
            print(
                "<section><strong>"
                + html.escape(k)
                + "</strong><pre>"
                + html.escape(json.dumps(v, ensure_ascii=False, indent=2))
                + "</pre></section>"
            )
    else:
        table = Table("Architecture quality", "Result", header_style="bold cyan")
        for k, v in data.items():
            table.add_row(k, json.dumps(v, ensure_ascii=False))
        Console(markup=False).print(table)
    return int(any(x["severity"] == "error" for x in data.get("violations", [])))
