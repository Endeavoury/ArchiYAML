"""Register the project and analysis tools."""

from pathlib import Path

from . import insights, interactive, maintenance, revisions, scanner


def register(new, commands):
    scan = new(
        "scan",
        "Infer application structure, API consumers, workers and data from local source",
        scanner.run,
        model=False,
    )
    scan.add_argument(
        "source",
        type=Path,
        nargs="?",
        default=Path("."),
        help="Source tree (default current directory)",
    )
    scan.add_argument(
        "-o",
        "--output",
        type=Path,
        default=Path("architecture"),
        help="New project directory (default architecture)",
    )
    inventory = scan.add_mutually_exclusive_group()
    inventory.add_argument(
        "--packages",
        action="store_true",
        help="Show the package inventory including external dependencies",
    )
    inventory.add_argument(
        "--local-only",
        action="store_true",
        help="Show the inventory of local project dependencies",
    )
    scan.add_argument(
        "--dry-run",
        action="store_true",
        help="Show the validated model as JSON without writing files",
    )
    commands.choices["init"].add_argument(
        "--template", choices=list(maintenance.BLUEPRINTS)
    )
    commands.choices["search"].add_argument(
        "--fuzzy", action="store_true", help="Include approximate title and ID matches"
    )
    commands.choices["lint"].add_argument(
        "--fix",
        action="store_true",
        help="Collapse identical view entries before linting",
    )
    watch = commands.choices["watch"]
    watch.add_argument(
        "--validate",
        action="store_true",
        help="Continuously validate in this terminal instead of serving",
    )
    watch.add_argument("--strict", action="store_true")
    new(
        "explore",
        "Browse objects and follow relationships in the terminal",
        interactive.ui,
    )
    new("wizard", "Choose a template, project title and owner", maintenance.initialize)
    new(
        "templates", "Browse validated starters", maintenance.initialize, model=False
    ).add_argument("operation", choices=["list"])
    for name in ("migrate", "upgrade", "format", "bulk"):
        c = new(
            name,
            {
                "migrate": "Migrate legacy resource namespaces",
                "upgrade": "Upgrade project YAML to the current namespace",
                "format": "Normalize YAML while retaining comments",
                "bulk": "Set a field across multiple objects",
            }[name],
            maintenance.rewrite,
            write=True,
        )
        if name == "bulk":
            c.add_argument("operation", choices=["edit"])
            c.add_argument("ids", nargs="*")
            c.add_argument("--field")
            c.add_argument("--value")
    for name, help_text in (
        ("cycles", "Find directed cycle groups"),
        ("score", "Score five quality dimensions"),
        ("audit", "Check governance and structural risks"),
        ("report", "Export an architecture quality report"),
        ("policy", "Check a governance policy"),
    ):
        c = new(name, help_text, insights.run)
        if name == "policy":
            c.add_argument("operation", choices=["validate"])
        c.add_argument(
            "--policy",
            type=Path,
            default=Path("policy.yaml") if name == "policy" else None,
        )
        c.add_argument("--format", choices=["table", "html", "json"], default="table")
    new("explain", "Explain a record and its connections", insights.run).add_argument(
        "id"
    )
    c = new(
        "diagram", "Generate a filtered Mermaid diagram or JSON subgraph", insights.run
    )
    for field in ("layer", "viewpoint", "focus"):
        c.add_argument("--" + field)
    c.add_argument("--depth", type=int, default=1)
    c.add_argument("--format", choices=["mermaid", "json"], default="mermaid")
    c.add_argument("--direction", choices=["TB", "BT", "LR", "RL"], default="LR")

    def language_server(args):
        from .language import serve

        return serve()

    new(
        "lsp",
        "Run the YAML language server over standard input/output",
        language_server,
        model=False,
    )
    new("blame", "Show Git line authors for a record", revisions.run).add_argument("id")
    new(
        "git", "Install a non-overwriting staged model validation hook", revisions.run
    ).add_argument("operation", choices=["install-hooks", "check-index"])
    c = new("changes", "Summarize semantic changes since a Git revision", revisions.run)
    c.add_argument("--since", required=True)
    c.add_argument("--format", choices=["markdown", "json"], default="markdown")
