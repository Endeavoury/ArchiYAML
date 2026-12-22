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
