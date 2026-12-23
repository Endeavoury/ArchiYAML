"""Host stateless Streamable HTTP MCP and the existing Flask API on one port."""

import os

from a2wsgi import WSGIMiddleware
from mcp.server.transport_security import TransportSecuritySettings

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
app.mount("/", WSGIMiddleware(rest))
