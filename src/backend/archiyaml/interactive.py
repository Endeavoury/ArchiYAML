"""Terminal wizard and keyboard model explorer using the same CLI mutations."""

import re
import sys
from contextlib import contextmanager

from . import get_neighbors, list_types, load
from .scaffold import check


def ask(label, default=""):
    answer = input(f"{label} [{default}] " if default else f"{label} ").strip()
    return answer or default


def choose(label, options):
    options = list(options)
    if not options:
        raise ValueError(f"No choices for {label}. Add objects first.")
    print("   ".join(f"{i}. {item}" for i, item in enumerate(options, 1)))
    while True:
        answer = ask(label)
        if answer in options:
            return answer
        if answer.isdecimal() and 1 <= int(answer) <= len(options):
            return options[int(answer) - 1]
        print("Enter a listed name or number.")


def wizard(args, model):
    if not sys.stdin.isatty():
        raise ValueError("Supply an ID and --kind, or use an interactive terminal")
    print("Create", args.resource, "in", args.file)
    relation = args.resource in ("relation", "relationship")
    if args.resource != "view" and not args.kind:
        groups = list_types()["relationships" if relation else "elements"]
        group = choose("Group", groups)
        args.kind = choose("Kind", groups[group])
    args.id = args.id or ask("ID")
    args.title = args.title or ask("Title", args.id)
    if relation:
        ids = [e["id"] for e in model["elements"]]
        args.source = args.source or choose("Source", ids)
        args.target = args.target or choose("Target", ids)
    if args.resource != "view":
        args.owner = args.owner or ask("Owner (optional)") or None
        if model["views"] and not args.view:
            view = ask("View (optional)  " + "  ".join(v["id"] for v in model["views"]))
            if view:
                args.view = [view]


def rows(model, section, query):
    return sorted(
        [
            r
            for r in model[section]
            if query.casefold()
            in " ".join(
                str(r.get(k, ""))
                for k in ("id", "type", "name", "description", "group")
            ).casefold()
        ],
        key=lambda r: (r.get("group", ""), r["id"]),
    )


def ui(args):
    if not sys.stdin.isatty() or not sys.stdout.isatty():
        raise ValueError("Run archiyaml ui in an interactive terminal")
    try:
        import curses
    except ImportError as exc:
        raise ValueError("Install curses support for your terminal") from exc
    from .cli import main

    @contextmanager
    def shell(screen):
        curses.def_prog_mode()
        curses.endwin()
        try:
            yield
        finally:
            curses.reset_prog_mode()
            screen.clear()

    def loop(screen):
        if curses.has_colors():
            curses.use_default_colors()
            curses.init_pair(1, curses.COLOR_CYAN, -1)
        tabs = [
            ("elements", "object"),
            ("relationships", "relation"),
            ("views", "view"),
        ]
        trail = []
        tab = index = 0
        query = ""
        while True:
            model = load(args.file)
            check(model, False, args.file)
            section, kind = tabs[tab]
            items = rows(model, section, query)
            index = max(0, min(index, len(items) - 1))
            current = items[index] if items else None
            screen.erase()
            h, w = screen.getmaxyx()
            split = max(12, w * 2 // 5)

            def line(y, x, text, style=0, width=None, h=h, w=w):
                if 0 <= y < h and x < w - 1:
                    try:
                        screen.addnstr(
                            y,
                            x,
                            re.sub(r"[\x00-\x1f]", " ", text),
                            min(width or w, w - x - 1),
                            style,
                        )
                    except curses.error:
                        pass

            accent = curses.A_BOLD | (
                curses.color_pair(1) if curses.has_colors() else 0
            )
            line(0, 0, "ArchiYAML   " + model["model"]["name"], accent)
            line(
                1,
                0,
                f"Tab   {section.upper()}   {len(items)}    / {query}",
                curses.A_BOLD,
            )
            start = max(0, index - max(1, h - 6))
            for y, item in enumerate(items[start : start + max(0, h - 4)], 2):
                label = item.get("group", item.get("type", "View")) + "  " + item["id"]
                line(
                    y,
                    0,
                    label.ljust(split - 1),
                    curses.A_REVERSE if item is current else 0,
                    split - 1,
                )
            if current:
                line(2, split, current.get("name", current["id"]), accent)
                details = [
                    current["id"],
                    current.get("type", "View"),
                    current.get("description", ""),
                ]
                details.extend(
                    f"{k}  {v}" for k, v in current.get("metadata", {}).items()
                )
                if kind == "object":
                    details.extend(
                        f"{n['relationship']}  {n['ref']}"
                        for n in get_neighbors(model, current["id"])
                    )
                elif kind == "relation":
                    details.append(current["source"] + " → " + current["target"])
                else:
                    details.extend(
                        n["ref"] for n in current["nodes"] + current["edges"]
                    )
                for y, value in enumerate(details[: max(0, h - 5)], 3):
                    line(y, split, value, accent if y == 4 or "  " in value else 0)
            line(
                h - 1,
                0,
                "↑↓ Move  ↵ Follow  b Back  y YAML  Tab Switch  / Search  a Add  e Edit  d Delete  u Undo  q Quit",
                accent,
            )
            screen.refresh()
            key = screen.getch()
            if key in (ord("q"), 27):
                return
            if key in (curses.KEY_UP, ord("k")):
                index -= 1
            elif key in (curses.KEY_DOWN, ord("j")):
                index += 1
            elif key == ord("b") and trail:
                tab, index, query = trail.pop()
            elif key in (10, 13, curses.KEY_ENTER) and current:
                if kind == "object":
                    links = [n["ref"] for n in get_neighbors(model, current["id"])]
                elif kind == "relation":
                    links = [current["source"], current["target"]]
                else:
                    links = [n["ref"] for n in current["nodes"] + current["edges"]]
                if links:
                    with shell(screen):
                        target = choose("Follow", links)
                    for i, (name, _) in enumerate(tabs):
                        ids = [r["id"] for r in rows(model, name, "")]
                        if target in ids:
                            trail.append((tab, index, query))
                            tab, index, query = i, ids.index(target), ""
                            break
            elif key == 9:
                tab = (tab + 1) % len(tabs)
                index = 0
                query = ""
            elif key == ord("y") and current:
                with shell(screen):
                    import yaml
                    from rich.console import Console
                    from rich.syntax import Syntax

                    Console().print(
                        Syntax(
                            yaml.safe_dump(
                                current, sort_keys=False, allow_unicode=True
                            ),
                            "yaml",
                            line_numbers=True,
                        )
                    )
                    ask("Enter to return")
            elif key in map(ord, "/aedu"):
                with shell(screen):
                    if key == ord("/"):
                        query = ask("Find (blank clears)")
                        index = 0
                        continue
                    if key == ord("a"):
                        argv = ["add", kind]
                    elif key == ord("u"):
                        argv = ["undo"]
                    elif current:
                        ident = current["id"]
                        if key == ord("d"):
                            if ask(f"Delete {ident}? [y/N]").lower() != "y":
                                continue
                            argv = ["delete", kind, ident]
                        else:
                            argv = ["edit", kind, ident]
                    else:
                        continue
                    if main([*argv, "--file", str(args.file)]):
                        ask("Press Enter to return")

    curses.wrapper(loop)
    return 0
