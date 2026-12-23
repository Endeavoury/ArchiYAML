"""Loopback-only static viewer with a small, explicit asset allowlist."""

import html
import json
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import quote, urlsplit

from . import load, resolve_view, with_kind_context
from .scaffold import check

ASSETS = Path(__file__).parent / "viewer"
if not ASSETS.is_dir():
    ASSETS = Path(__file__).parents[3] / "gh-pages"
STATIC = {
    "main.js": "text/javascript",
    "styles.css": "text/css",
    "brand.svg": "image/svg+xml",
    "media/inter-latin-wght-normal.woff2": "font/woff2",
}
PAGE = """<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ArchiYAML</title><link rel="icon" href="brand.svg"><link rel="stylesheet" href="styles.css">
</head><body data-project="{file}"><archy-viewer></archy-viewer>
<script src="main.js" type="module"></script>{watch}</body></html>"""
WATCH = """<script>
let previous;
setInterval(async () => {
  try {
    const response = await fetch('/revision');
    if (!response.ok) return;
    const current = await response.text();
    if (previous !== undefined && previous !== current) location.reload();
    previous = current;
  } catch {}
}, 1000);
</script>"""


def revision(path):
    from .io import load as read

    item = read(path)
    folder = item.get("spec", item)["elements"]
    files = [path]
    if (
        isinstance(folder, str)
        and Path(folder).name == folder
        and folder not in (".", "..")
    ):
        directory = path.parent / folder
        if not directory.is_symlink():
            files.extend(sorted(directory.glob("*.yaml")))
    return json.dumps(
        [
            (p.name, p.stat().st_mtime_ns, p.stat().st_size)
            for p in files
            if not p.is_symlink()
        ]
    )


def handler(path, watch):
    # Resolve bundled files once, before any request can influence a path or MIME type.
    assets = {
        "/" + name: ((ASSETS / name).read_bytes(), mime)
        for name, mime in STATIC.items()
    }

    class Viewer(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.headers.get("Host", "").split(":")[0] not in (
                "127.0.0.1",
                "localhost",
            ):
                self.send_error(403)
                return
            route = urlsplit(self.path).path
            try:
                if route == "/":
                    data = PAGE.format(
                        file=html.escape(path.name), watch=WATCH if watch else ""
                    ).encode()
                    mime = "text/html; charset=utf-8"
                elif route == "/model.json":
                    model = load(path)
                    warnings = check(model, False, path)
                    data = json.dumps(
                        {**with_kind_context(model), "warnings": warnings},
                        allow_nan=False,
                    ).encode()
                    mime = "application/json"
                elif route == "/revision" and watch:
                    data = revision(path).encode()
                    mime = "application/json"
                elif route in assets:
                    data, mime = assets[route]
                else:
                    self.send_error(404)
                    return
            except (OSError, ValueError, TypeError, AttributeError, KeyError):
                self.send_error(422, "Unable to load preview model")
                return
            self.send_response(200)
            self.send_header("Content-Type", mime)
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def log_message(self, *args):
            pass

    return Viewer


def serve(args):
    model = load(args.file)
    check(model, False, args.file)
    if args.view:
        resolve_view(model, args.view)
    if not 0 <= args.port <= 65535:
        raise ValueError("Choose a local port between 0 and 65535")
    with ThreadingHTTPServer(
        ("127.0.0.1", args.port), handler(args.file, args.command == "watch")
    ) as server:
        url = f"http://127.0.0.1:{server.server_port}/"
        if args.view:
            url += "#view/" + quote(args.view, safe="")
        print(f"{url}   Ctrl+C to stop", flush=True)
        if args.command == "open" or args.browser:
            webbrowser.open(url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
    return 0
