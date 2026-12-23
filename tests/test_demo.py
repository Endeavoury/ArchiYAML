import asyncio
from pathlib import Path

from mcp import Client

from backend.api.context import create_server
from tools.demo_mcp import show_layers


def test_order_demo(capsys):
    async def run():
        async with Client(create_server(Path("docs/demo"))) as client:
            assert "Mounted projects: orders.yaml" in await show_layers(
                client, "missing.yaml"
            )
            assert await show_layers(client, "orders.yaml") is None

    asyncio.run(run())
    output = capsys.readouterr().out
    for level, view, edge in [
        ("enterprise", "outcomes", "achieves"),
        ("domain", "operations", "implements"),
        ("solution", "services", "supports"),
        ("system", "deployment", "hosts"),
    ]:
        assert f"{level} / {view}" in output
        assert f"[{edge}]" in output
    assert "(tracking) --Serving [supports]--> Fulfill order (fulfill)" in output
    assert "Warning:" not in output


def test_traversal():
    import pytest

    from archiyaml import load
    from archiyaml.analysis import impact, orphans

    model = load("docs/demo/orders.yaml")
    assert not orphans(model)
    assert impact(model, "runtime", 1)["truncated"]
    assert impact(model, "runtime", kind="Serving")["items"] == []
    assert len(impact(model, "reliable", direction="upstream")["items"]) == 4
    model["relationships"].append(
        {"id": "back", "type": "Flow", "source": "reliable", "target": "runtime"}
    )
    assert len(impact(model, "runtime")["items"]) == 4
    with pytest.raises(ValueError):
        impact(model, "runtime", depth=21)
    with pytest.raises(KeyError):
        impact(model, "missing")


def test_trace_tools():
    async def run():
        async with Client(create_server(Path("docs/demo"))) as client:
            for name, args in [
                ("analyze_impact", {"id": "runtime"}),
                ("trace_layers", {"id": "runtime"}),
                ("find_path", {"id": "runtime", "target": "reliable"}),
                ("find_orphans", {}),
                ("get_architecture_summary", {}),
            ]:
                result = await client.call_tool(name, {"path": "orders.yaml", **args})
                assert not result.is_error, result.content
                if args:
                    assert [
                        s["id"] for s in result.structured_content["items"][-1]["path"]
                    ] == ["hosts", "supports", "implements", "achieves"]

    asyncio.run(run())
