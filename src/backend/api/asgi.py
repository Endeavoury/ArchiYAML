"""Host stateless Streamable HTTP MCP and the existing Flask API on one port."""

import asyncio
import os

from a2wsgi import WSGIMiddleware
from mcp.server.transport_security import TransportSecuritySettings
from starlette.responses import Response, StreamingResponse

from archiyaml import store

from .context import create_server
from .server import app as rest

mcp = create_server(rest.config["MODELS"])
app = mcp.streamable_http_app(
    stateless_http=True,
    json_response=True,
    transport_security=TransportSecuritySettings(
        allowed_hosts=[
            "127.0.0.1:*",
            "localhost:*",
            "[::1]:*",
            os.environ.get("ARCHIYAML_MCP_HOST", "api:8000"),
        ],
        allowed_origins=["http://127.0.0.1:*", "http://localhost:*", "http://[::1]:*"],
    ),
)


def head_revision(path):
    with store.connection(path) as db:
        return db.execute("SELECT max(revision) FROM revisions").fetchone()[0]


async def events(request):
    path = os.getenv("ARCHIYAML_DB")
    if not path:
        return Response(status_code=404)

    async def stream():
        previous = None
        idle = 0
        while True:
            current = await asyncio.to_thread(head_revision, path)
            if current != previous:
                yield f"data: {current}\n\n"
                previous = current
                idle = 0
            elif idle >= 30:
                yield ": heartbeat\n\n"
                idle = 0
            await asyncio.sleep(0.5)
            idle += 1

    return StreamingResponse(
        stream(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-store", "X-Accel-Buffering": "no"},
    )


app.add_route("/api/workspace/events", events, methods=["GET"])
app.mount("/", WSGIMiddleware(rest))
