"""Model inspection, formatted exports and bounded graph traversal."""

import csv
import json
import sys
from collections import defaultdict
from difflib import SequenceMatcher

import yaml
from rich.text import Text
from rich.tree import Tree

from . import get_neighbors, load, validate
from .analysis import impact
from .quality import quality
from .review import decisions
from .terminal import console, records

SECTIONS = {
    "object": "elements",
    "element": "elements",
    "relation": "relationships",
    "relationship": "relationships",
    "view": "views",
}


def formats(cmd, default="table"):
    cmd.add_argument(
        "--format",
        "-o",
        choices=("table", "json", "yaml", "csv", "tree"),
        default=default,
    )


def filters(cmd):
    for field in ("kind", "group", "owner", "source", "target"):
        cmd.add_argument("--" + field)
    cmd.add_argument(
        "--unused", action="store_true", help="Only records absent from all views"
    )
    formats(cmd)


def display(items, fmt):
    if fmt == "json":
        print(json.dumps(items, ensure_ascii=False, indent=2))
    elif fmt == "yaml":
        print(yaml.safe_dump(items, allow_unicode=True, sort_keys=False), end="")
    elif fmt == "csv":
        rows = items if isinstance(items, list) else [items]
        writer = csv.DictWriter(
            sys.stdout, fieldnames=list(dict.fromkeys(k for row in rows for k in row))
        )
        writer.writeheader()
        for row in rows:
            writer.writerow(
                {
                    k: json.dumps(v, ensure_ascii=False)
                    if isinstance(v, (dict, list))
                    else v
                    for k, v in row.items()
                }
            )
    elif fmt == "tree":
        root = Tree("ArchiYAML")
        groups = {}
        for row in items if isinstance(items, list) else [items]:
            group = row.get("group", row.get("type", "View"))
            if group not in groups:
                groups[group] = root.add(Text(group, "bold cyan"))
            node = groups[group].add(
                Text(
                    row["id"] + "  " + row.get("type", "") + "  " + row.get("name", "")
                )
            )
            if "source" in row:
                node.add(Text(row["source"] + " → " + row["target"]))
        console(sys.stdout).print(root)
    elif isinstance(items, list):
        for row in items:
            print(row["id"], row.get("type", "View"), row.get("name", ""))
    else:
        for key, value in items.items():
            print(
                f"{key:22}",
                json.dumps(value, ensure_ascii=False)
                if isinstance(value, (list, dict))
                else value,
            )


def listing(args, model):
    sections = (
        [SECTIONS[args.resource]]
        if args.command == "list"
        else ["elements", "relationships", "views"]
    )
    used = {
        item["ref"] for view in model["views"] for item in view["nodes"] + view["edges"]
    }
    rows = []
    for section in sections:
        for item in model[section]:
            indexes = {
                **item,
                "kind": item.get("type", "View"),
                "owner": item.get("metadata", {}).get("owner"),
            }
            if any(
                getattr(args, k) is not None and getattr(args, k) != indexes.get(k)
                for k in ("kind", "group", "owner", "source", "target")
            ):
                continue
            if args.unused and item["id"] in used:
                continue
            if (
                args.command == "search"
                and args.query.casefold()
                not in json.dumps(item, ensure_ascii=False).casefold()
                and not (
                    getattr(args, "fuzzy", False)
                    and any(
                        SequenceMatcher(
                            None, args.query.casefold(), s.casefold()
                        ).ratio()
                        >= 0.68
                        for s in [
                            item["id"],
                            item.get("name", ""),
                            *item.get("name", "").split(),
                        ]
                    )
                )
            ):
                continue
            rows.append(item)
    if args.format == "table" and len(sections) == 1 and sections[0] != "views":
        records(args.file, rows, sections[0] == "relationships")
    else:
        display(rows, args.format)
    return 0


def lookup(model, resource, ident):
    for entry in model[SECTIONS[resource]]:
        if entry["id"] == ident:
            return entry
    raise ValueError(f"Unknown {resource} ID {ident}")


def inspect(args):
    model = load(args.file)
    report = validate(model, file=args.file)
    if report["errors"]:
        raise ValueError("\n".join(report["errors"]))
    if args.command == "search":
        return listing(args, model)
    if args.command in ("get", "describe"):
        item = lookup(model, args.resource, args.id).copy()
        if args.command == "describe" and args.resource != "view":
            item["views"] = [
                v["id"]
                for v in model["views"]
                if any(n["ref"] == args.id for n in v["nodes"] + v["edges"])
            ]
            item["neighbors"] = get_neighbors(model, args.id)
            item["decisions"] = decisions(model, args.id)
        display(item, args.format)
    elif args.command == "neighbors":
        rows = get_neighbors(model, args.id)
        if args.format == "table":
            for row in rows:
                print(row["relationship"], row["ref"])
        else:
            display(
                [{"id": r["ref"], "relationship": r["relationship"]} for r in rows],
                args.format,
            )
    elif args.command in ("tree", "dependencies", "path"):
        target = getattr(args, "target", None)
        result = impact(
            model,
            args.id,
            depth=args.depth,
            direction=args.direction,
            target=target,
            limit=args.limit,
        )
        if args.json:
            display(result, "json")
        else:
            root = Tree(Text(args.id, "bold cyan"))
            nodes = {args.id: root}
            for item in result["items"]:
                parent = args.id
                for edge in item["path"]:
                    forward = edge["source"] == parent
                    child = edge["target" if forward else "source"]
                    arrow = "↔" if edge["undirected"] else ("→" if forward else "←")
                    if child not in nodes:
                        nodes[child] = nodes[parent].add(
                            Text(f"{edge['type']} {arrow} {child}  ({edge['id']})")
                        )
                    parent = child
            console(sys.stdout).print(root)
            if result["truncated"]:
                print("Traversal limited by depth or record count")
            if target and not result["items"]:
                raise ValueError("No matching path within these limits")
    else:
        info = quality(model, report["warnings"])
        groups = defaultdict(list)
        for obj in model["elements"]:
            groups[(obj["type"], obj.get("name", obj["id"]).strip().casefold())].append(
                obj["id"]
            )
        duplicates = [ids for ids in groups.values() if len(ids) > 1]
        visible = {n["ref"] for v in model["views"] for n in v["nodes"]}
        coverage = round(100 * len(visible) / max(1, len(model["elements"])), 1)
        stats = {
            **info.pop("counts"),
            "viewCoveragePercent": coverage,
            "warnings": len(report["warnings"]),
        }
        info["duplicates"] = duplicates
        if args.command in ("duplicates", "orphans"):
            data = {args.command: info[args.command]}
        elif args.command == "stats":
            data = stats
        else:
            data = {**stats, **info}
        display(data, "json" if args.json else "table")
        if args.command == "lint" and any(info.values()):
            return 1
    return 0
