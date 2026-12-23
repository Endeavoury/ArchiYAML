import asyncio
import json
from pathlib import Path

from mcp import Client

from backend.api.context import create_server


def test_agent_queries():
    async def run():
        async with Client(create_server(Path("tests/fixtures"))) as client:
            tools = (await client.list_tools()).tools
            assert len(tools) == 11
            assert all(
                t.annotations.read_only_hint and not t.annotations.open_world_hint
                for t in tools
            )

            async def call(tool, **params):
                result = await client.call_tool(tool, params)
                assert not result.is_error, result.content
                return result.structured_content

            items = (await call("list_projects"))["items"]
            assert any(r["path"] == "orders.yaml" for r in items)
            assert (
                "ApplicationService"
                in (await call("list_types"))["elements"]["application"]
            )
            path = "enterprise.yaml"
            assert (await call("list_views", path=path))["items"][0]["id"] == "outcomes"
            result = await call(
                "search_elements",
                path=path,
                query="TRACK",
                owner="order-platform",
                kind="ApplicationService",
            )
            assert [item["id"] for item in result["items"]] == ["tracking"]
            page = await call("search_elements", path=path, offset=1, limit=1)
            assert page["total"] > 1 and len(page["items"]) == 1
            item = await call("get_element", path=path, id="tracking")
            assert item["views"] == ["outcomes", "rollout"]
            assert item["kind"] == await call(
                "describe_kind", kind="ApplicationService"
            )
            neighbors = await call("get_neighbors", path=path, id="tracking")
            assert {item["direction"] for item in neighbors["items"]} == {
                "incoming",
                "outgoing",
            }
            link = await call("get_relationship", path=path, id="supports")
            assert (
                link["source"]["id"] == "tracking" and link["target"]["id"] == "fulfill"
            )
            assert link["kind"]["sourceRole"] == "provider"
            view = await call("resolve_view", path=path, id="outcomes")
            assert "Node" not in view["kinds"]
            model = await call("export_json", path=path)
            assert model["data"]["model"]["id"] == "logistics"
            assert (await call("validate", path=path, strict=True)) == {
                "errors": [],
                "warnings": [],
            }

            resources = (await client.list_resources()).resources
            assert len(resources) == 2
            assert len((await client.list_resource_templates()).resource_templates) == 4
            for uri, expected in [
                ("archiyaml://workspace/projects", {"items": items}),
                ("archiyaml://workspace/enterprise.yaml", model),
                ("archiyaml://workspace/enterprise.yaml/views/outcomes", view),
                ("archiyaml://workspace/enterprise.yaml/elements/tracking", item),
                (item["kind"]["uri"], item["kind"]),
            ]:
                response = await client.read_resource(uri)
                assert json.loads(response.contents[0].text) == expected

    asyncio.run(run())


def test_workspace_limits_and_warnings(tmp_path):
    text = Path("tests/fixtures/orders.json").read_text()
    path = tmp_path / "orders.yaml"
    path.write_text(text.replace("Serving", "Realization"))
    (tmp_path / "link.yaml").symlink_to(path)
    (tmp_path / "bad.yaml").write_text("a: [")
    (tmp_path / "deep.yaml").write_text("[" * 70 + "]" * 70)
    (tmp_path / "large.yaml").write_bytes(b" " * 8388609)

    async def run():
        async with Client(create_server(tmp_path)) as client:
            for filename in [
                "../orders.yaml",
                str(path),
                "link.yaml",
                "http://host/example.yaml",
                "deep.yaml",
                "large.yaml",
                "bad.yaml",
            ]:
                result = await client.call_tool("export_json", {"path": filename})
                assert result.is_error
                assert result.structured_content["code"] in {
                    "not_found",
                    "invalid_model",
                }
                assert str(tmp_path) not in str(result.structured_content)
            args = {"path": "orders.yaml"}
            assert (await client.call_tool("list_views", args)).structured_content[
                "warnings"
            ]
            assert (
                await client.call_tool("validate", {**args, "strict": True})
            ).structured_content["errors"]
            path.write_text(text)
            assert not (await client.call_tool("validate", args)).structured_content[
                "warnings"
            ]
            assert (
                await client.call_tool("search_elements", {**args, "limit": 101})
            ).is_error
            assert (
                await client.call_tool("get_element", {**args, "id": "missing"})
            ).is_error

    asyncio.run(run())
