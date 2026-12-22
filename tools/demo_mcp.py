"""Show the views and directed relationships returned by a running ArchiYAML server."""

import argparse
import asyncio

from mcp import Client


async def show_layers(client, path):
    async def call(tool, **params):
        result = await client.call_tool(tool, params)
        if result.is_error:
            raise ValueError(f"{tool} failed for {path}: {result.content}")
        return result.structured_content

    projects = [item["path"] for item in (await call("list_projects"))["items"]]
    if path not in projects:
        return f"Missing {path}. Mounted projects: {', '.join(projects) or 'none'}"

    diagnostics = await call("validate", path=path)
    if diagnostics["errors"]:
        return "\n".join(diagnostics["errors"])
    for warning in diagnostics["warnings"]:
        print("Warning:", warning)

    views = await call("list_views", path=path)
    print(path, "-", views["model"]["name"])
    for view in views["items"]:
        result = await call("resolve_view", path=path, id=view["id"])
        data = result["data"]
        print(f"{view.get('architecture', 'unlabeled')} / {view['id']}")
        names = {
            item["id"]: item["name"] for item in data["elements"] if "name" in item
        }
        for link in data["relationships"]:
            source, target = link["source"], link["target"]
            print(
                f"  {names.get(source, source)} ({source})"
                f" --{link['type']} [{link['id']}]--> "
                f"{names.get(target, target)} ({target})"
            )


async def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", nargs="?", default="architecture.yaml")
    parser.add_argument("--url", default="http://127.0.0.1:8000/mcp")
    args = parser.parse_args()
    async with Client(args.url) as client:
        try:
            error = await show_layers(client, args.path)
        except ValueError as exc:
            error = str(exc)
    if error:
        parser.error(error)


if __name__ == "__main__":
    asyncio.run(main())
