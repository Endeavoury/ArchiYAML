"""Register the project and analysis tools."""

from . import insights, interactive, maintenance


def register(new, commands):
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
    new(
        "cycles", "Find directed cycle groups and potential cut points", insights.run
    ).add_argument("--format", choices=["table", "json"], default="table")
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
