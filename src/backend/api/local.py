"""Loopback development entry point serving the built viewer beside REST and MCP."""

from pathlib import Path

from flask import send_from_directory

from .asgi import app
from .server import app as rest

__all__ = ["app"]

DIST = Path(__file__).resolve().parents[2] / "frontend/dist/build/browser"


@rest.get("/viewer/")
@rest.get("/viewer/<path:asset>")
def viewer(asset="index.html"):
    response = send_from_directory(DIST, asset)
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; img-src 'self' blob:; style-src 'self' 'unsafe-inline'; object-src 'none'; frame-ancestors 'none'; base-uri 'none'"
    )
    return response
