"""Integration check for the example workspace via a running MCP HTTP endpoint."""

import asyncio
import json
import sys
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from mcp import Client


async def check(url, mode):
    async with Client(url, mode=mode) as client:
        tools = (await client.list_tools()).tools
        assert tools and all(t.annotations.read_only_hint for t in tools)
        result = await client.call_tool(
            "get_neighbors", {"path": "intelligence.yaml", "id": "briefing-service"}
        )
        assert not result.is_error, result.content
        link = result.structured_content["items"][0]
        assert (
            link["relationship"]["type"] == "Serving"
            and link["neighbor"]["id"] == "disseminate"
        )
        view = await client.read_resource(
            "archyaml://workspace/intelligence.yaml/views/overview"
        )
        assert json.loads(view.contents[0].text)["data"]["view"]["id"] == "overview"
        print(
            client.protocol_version,
            len(tools),
            "read-only tools, dependency and view checks passed",
        )


def main():
    url = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8000/mcp"
    for mode in ("auto", "legacy"):
        asyncio.run(check(url, mode))
    req = Request(
        url,
        data=b"{}",
        headers={
            "Origin": "https://untrusted.invalid",
            "Content-Type": "application/json",
        },
    )
    try:
        with urlopen(req, timeout=5):
            raise AssertionError("Unexpected origin accepted")
    except HTTPError as exc:
        assert exc.code == 403
    print("Unexpected origin rejected")


if __name__ == "__main__":
    main()
