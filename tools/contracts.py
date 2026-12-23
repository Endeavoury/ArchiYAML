"""Generate public CLI names, REST routes and MCP input contracts."""

import argparse
import asyncio
import json
from pathlib import Path

from mcp import Client

from archiyaml.cli import command_parser
from backend.api.context import create_server
from backend.api.server import app


async def contracts():
    commands = next(
        a
        for a in command_parser()._actions
        if isinstance(a, argparse._SubParsersAction)
    )
    cli = {
        name: [a.option_strings or [a.dest] for a in command._actions]
        for name, command in commands.choices.items()
    }
    routes = sorted(
        f"{method} {r.rule}"
        for r in app.url_map.iter_rules()
        for method in r.methods
        if method in ("GET", "POST")
    )
    routes = sorted([*routes, "GET /api/workspace/events"])
    async with Client(create_server(Path("tests/fixtures"))) as client:
        tools = {t.name: t.input_schema for t in (await client.list_tools()).tools}
    return {"cli": cli, "rest": routes, "mcp": tools}


if __name__ == "__main__":
    Path("docs/contracts.json").write_text(
        json.dumps(asyncio.run(contracts()), indent=2, sort_keys=True) + "\n"
    )
