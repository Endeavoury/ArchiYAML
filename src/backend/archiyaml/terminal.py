"""Terminal presentation. Keep pipes and explicit JSON free of decoration."""

import argparse
import os
import sys
from pathlib import Path
from typing import ClassVar

from rich import box
from rich.console import Console
from rich.highlighter import JSONHighlighter
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from rich_argparse import RawDescriptionRichHelpFormatter

from .preferences import default_model, read

DEFAULT_MODEL = default_model()
THEME = read().get("theme", "auto")


def model_argument(parser):
    parser.add_argument(
        "file",
        type=Path,
        nargs="?",
        default=DEFAULT_MODEL,
        help="YAML model (defaults to the active model or ./architecture.yaml)",
    )


def interactive(stream):
    return THEME != "plain" and stream.isatty() and os.environ.get("TERM") != "dumb"


def console(stream):
    from rich.theme import Theme

    return Console(
        theme=Theme(
            {
                "cyan": "blue",
                "bright_white": "black",
                "bright_cyan": "blue",
                "green": "dark_green",
            }
        )
        if THEME == "light"
        else Theme({"cyan": "bright_cyan", "green": "bright_green"})
        if THEME == "dark"
        else None,
        file=stream,
        markup=False,
        highlight=False,
        color_system=None if "NO_COLOR" in os.environ else "auto",
    )


def counts(model):
    return "    ·    ".join(
        f"{len(model[key])} {key[:-1] if len(model[key]) == 1 else key}"
        for key in ("elements", "relationships", "views")
    )


def home(model=None):
    out = console(sys.stdout)
    heading = Text("Archi", "bold bright_white")
    heading.append("YAML", "bold bright_cyan")
    heading.append(f"    {DEFAULT_MODEL}", "dim")
    if model is not None:
        heading.append("\n\n" + model["model"]["name"], "bold green")
        heading.append("\n" + counts(model))
    else:
        heading.append("\nCreate a project here with ")
        heading.append("archiyaml init", "bold green")
    out.print(Panel(heading, border_style="cyan", padding=(0, 2)))
    commands = Table.grid(padding=(0, 2))
    commands.add_column(style="bold cyan")
    commands.add_column()
    for group, names in (
        ("Model", "ui   list   get   add   edit   delete   clone   rename   move"),
        ("Fields", "set   unset   tag   label"),
        (
            "Explore",
            "explore   search   neighbors   tree   dependencies   path   explain",
        ),
        (
            "Quality",
            "stats   doctor   lint   duplicates   orphans   cycles   score   audit",
        ),
        ("History", "history   undo   redo   snapshot"),
        ("Local", "serve   open   watch   config   context   completion"),
        ("Review", "validate   view   impact   diff   diagram   report   policy"),
        ("Git", "git   changes   blame"),
        ("Maintain", "bulk   migrate   upgrade   format   lsp"),
        ("Catalog", "types   describe   template   templates   wizard"),
        ("Projects", "init   chat   scaffold   export   import-xml   export-xml"),
        ("Workspace", "db-init   db-export   db-history   db-restore   editor"),
        ("Inventory", "discover-aws"),
    ):
        commands.add_row(group, names)
    out.print(commands)
    out.print()
    out.print(Text("Try next", "bold green"))
    for example in (
        ("list object", "list relation", "edit", "validate --strict")
        if model is not None
        else ("init", "add object tracking --kind ApplicationService", "list object")
    ):
        out.print(Text("  archiyaml " + example, "cyan"))
    out.print(
        Text("Run archiyaml --help or archiyaml COMMAND --help for details.", "dim")
    )


class HelpFormatter(RawDescriptionRichHelpFormatter):
    styles: ClassVar = {
        **RawDescriptionRichHelpFormatter.styles,
        "argparse.groups": "bold bright_cyan",
        "argparse.prog": "bold green",
        "argparse.args": "bold cyan",
    }


class Parser(argparse.ArgumentParser):
    def __init__(self, *args, **kwargs):
        kwargs.setdefault(
            "formatter_class",
            HelpFormatter
            if interactive(sys.stdout) and "NO_COLOR" not in os.environ
            else argparse.RawDescriptionHelpFormatter,
        )
        if sys.version_info >= (3, 14):
            kwargs["color"] = False
        super().__init__(*args, **kwargs)

    def print_help(self, file=None):
        stream = file or sys.stdout
        if interactive(stream):
            heading = Text("Archi", "bold bright_white")
            heading.append("YAML", "bold bright_cyan")
            if self.prog != "archiyaml":
                heading.append("  /  " + self.prog.split()[-1], "bold green")
            if self.prog == "archiyaml" or self.get_default("file") == DEFAULT_MODEL:
                heading.append(f"   ·   default  {DEFAULT_MODEL}", "dim")
            console(stream).print(Panel(heading, border_style="cyan", padding=(0, 1)))
        super().print_help(stream)

    def error(self, message):
        if not interactive(sys.stderr):
            super().error(message)
        diagnostic("Error", f"{message}\nRun {self.prog} --help for usage.")
        self.exit(2)


def diagnostic(level, message):
    if not interactive(sys.stderr):
        print(level, message, file=sys.stderr)
        return
    warning = level.lower().startswith("warn")
    console(sys.stderr).print(
        Panel(
            Text(str(message)),
            title="Warning" if warning else "Error",
            title_align="left",
            border_style="yellow" if warning else "red",
        )
    )


def status(title, lines, *, stream=None, preview=False):
    stream = stream or sys.stdout
    if not interactive(stream):
        print(title, *lines, sep="\n", file=stream)
        return
    details = Text("\n".join(map(str, lines)))
    console(stream).print(
        Panel(
            details,
            title=Text(title, "bold"),
            title_align="left",
            border_style="yellow" if preview else "green",
        )
    )


def records(path, items, relation):
    if not interactive(sys.stdout):
        for item in items:
            endpoint = f"  {item['source']} -> {item['target']}" if relation else ""
            print(
                f"{item['id']}  {item['type']}{endpoint}  {item.get('name', '')}".rstrip()
            )
        return
    out = console(sys.stdout)
    name = "Relationships" if relation else "Objects"
    table = Table(
        title=Text(f"{name}  ·  {len(items)}    {path}", "bold cyan"),
        title_justify="left",
        box=box.ROUNDED,
        border_style="cyan",
        header_style="bold",
        expand=True,
        row_styles=["", "dim"],
    )
    table.add_column("ID", style="bold cyan")
    compact = out.width < 72
    if not compact:
        table.add_column("Kind", style="green")
    table.add_column("Source → Target" if relation else "Title", ratio=2)
    if relation and not compact:
        table.add_column("Title", ratio=1)
    for item in items:
        title = item.get("name", "")
        row = [item["id"]]
        if compact:
            row[0] += "\n" + item["type"]
        else:
            row.append(item["type"])
        if relation:
            endpoints = f"{item['source']} → {item['target']}"
            if compact:
                row.append((endpoints + "\n" + title).rstrip())
            else:
                row.extend([endpoints, title])
        else:
            row.append(title)
        table.add_row(*map(Text, row))
    out.print(table)


def write_json(payload, plain=False):
    if plain or not interactive(sys.stdout):
        sys.stdout.write(payload)
    else:
        console(sys.stdout).print(JSONHighlighter()(payload), end="", soft_wrap=True)
