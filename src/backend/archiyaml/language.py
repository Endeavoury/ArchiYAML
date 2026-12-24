"""Small full-document LSP server. Only inspect buffers supplied by the editor."""

import json
import re
import sys
from functools import cache

from . import list_types, validate
from .io import parse_yaml
from .kinds import describe_kind
from .project import check_document
from .validation import rules


@cache
def vocabulary():
    return {name: describe_kind(name) for name in list_types()["semantics"]}


def diagnostics(text):
    try:
        doc = parse_yaml(text.encode(), "editor")
        if isinstance(doc, dict) and doc.get("format") == "architecture/v1":
            errors = validate(doc)["errors"]
            if errors:
                raise ValueError(errors[0])
        elif isinstance(doc, dict) and (
            doc.get("apiVersion") or doc.get("format") == "architecture/v2"
        ):
            if doc.get("kind") == "Policy":
                return []
            name = (
                "project"
                if doc.get("kind") == "Architecture" or "format" in doc
                else "element"
            )
            check_document(name, "editor", doc)
        elif (
            isinstance(doc, list)
            and doc
            and isinstance(doc[0], dict)
            and "apiVersion" in doc[0]
        ):
            check_document("relationship", "editor", doc)
    except ValueError as exc:
        match = re.search(r"line (\d+)", str(exc))
        line = max(0, int(match[1]) - 1) if match else 0
        return [
            {
                "range": {
                    "start": {"line": line, "character": 0},
                    "end": {"line": line, "character": 1},
                },
                "message": str(exc),
                "source": "ArchiYAML",
                "severity": 1,
            }
        ]
    return []


def complete(text, position, buffers):
    names = vocabulary()
    lines = text.split("\n")
    line = lines[position["line"]]
    if re.search(r"\b(source|target):", line):
        ids = set()
        for source in buffers:
            try:
                obj = parse_yaml(source.encode(), "editor")
            except ValueError:
                continue
            if (
                isinstance(obj, dict)
                and isinstance(obj.get("kind"), str)
                and obj["kind"] in names
            ):
                meta = obj.get("metadata")
                if isinstance(meta, dict) and isinstance(meta.get("name"), str):
                    ids.add(meta["name"])
        return [{"label": i, "kind": 6} for i in sorted(ids)]
    if re.search(r"\bapiVersion:", line):
        return [{"label": "archiyaml/v1", "kind": 12}]
    if not re.search(r"\b(kind|type):", line):
        return [
            {"label": k, "insertText": k + ": ", "kind": 10}
            for k in (
                "apiVersion",
                "kind",
                "metadata",
                "name",
                "title",
                "description",
                "spec",
                "owner",
                "source",
                "target",
                "views",
                "relationships",
            )
        ]
    # Use endpoint kinds from open element documents or inline records.
    types = {}
    for source in buffers:
        try:
            doc = parse_yaml(source.encode(), "editor")
        except ValueError:
            continue
        if not isinstance(doc, dict):
            continue
        meta = doc.get("metadata")
        if (
            isinstance(meta, dict)
            and isinstance(meta.get("name"), str)
            and isinstance(doc.get("kind"), str)
        ):
            types[meta["name"]] = doc.get("kind")
        if isinstance(doc.get("elements"), list):
            for e in doc["elements"]:
                if (
                    isinstance(e, dict)
                    and isinstance(e.get("id"), str)
                    and isinstance(e.get("type"), str)
                ):
                    types[e["id"]] = e.get("type")
    block = []
    for row in lines[position["line"] :]:
        if block and row.lstrip().startswith("- "):
            break
        block.append(row)
    src, dst = [
        re.search(r"\b" + k + r":\s*['\"]?([\w.-]+)", "\n".join(block))
        for k in ("source", "target")
    ]
    if src and dst:
        a, b = types.get(src[1]), types.get(dst[1])
        names = {
            k: v
            for k, v in names.items()
            if v["category"] == "relationship"
            and (not a or not b or rules().get((a, k, b)) == "allow")
        }
    return [
        {"label": k, "kind": 13, "detail": v["group"], "documentation": v["definition"]}
        for k, v in names.items()
    ]


def serve():
    stream = sys.stdin.buffer
    buffers = {}

    def send(**fields):
        data = json.dumps({"jsonrpc": "2.0", **fields}).encode()
        sys.stdout.buffer.write(f"Content-Length: {len(data)}\r\n\r\n".encode() + data)
        sys.stdout.buffer.flush()

    stopped = False
    while True:
        headers = {}
        while True:
            line = stream.readline()
            if not line:
                return 0
            if not line.strip():
                break
            key, _, value = line.partition(b":")
            headers[key.lower()] = value.strip()
        size = int(headers[b"content-length"])
        if not 0 < size <= 16 * 1024 * 1024:
            raise ValueError("Invalid LSP message size")
        msg = json.loads(stream.read(size))
        method = msg.get("method")
        p = msg.get("params") or {}
        doc = p.get("textDocument", {})
        uri = doc.get("uri")
        result = None
        if method == "initialize":
            result = {
                "capabilities": {
                    "textDocumentSync": 1,
                    "hoverProvider": True,
                    "completionProvider": {"triggerCharacters": [":", " "]},
                }
            }
        elif method == "shutdown":
            stopped = True
        elif method == "exit":
            return 0 if stopped else 1
        elif method in (
            "textDocument/didOpen",
            "textDocument/didChange",
            "textDocument/didClose",
        ):
            if method.endswith("Close"):
                buffers.pop(uri, None)
            else:
                buffers[uri] = (
                    doc["text"] if "text" in doc else p["contentChanges"][-1]["text"]
                )
            send(
                method="textDocument/publishDiagnostics",
                params={
                    "uri": uri,
                    "diagnostics": diagnostics(buffers[uri]) if uri in buffers else [],
                },
            )
        elif method in ("textDocument/completion", "textDocument/hover"):
            text = buffers.get(uri, "")
            pos = p["position"]
            lines = text.split("\n")
            if 0 <= pos["line"] < len(lines):
                if method.endswith("completion"):
                    result = complete(text, pos, buffers.values())
                else:
                    line = lines[pos["line"]]
                    offset = len(
                        line.encode("utf-16-le")[: pos["character"] * 2].decode(
                            "utf-16-le", "ignore"
                        )
                    )
                    for match in re.finditer(r"\w+", line):
                        if (
                            match.start() <= offset <= match.end()
                            and match[0] in vocabulary()
                        ):
                            info = vocabulary()[match[0]]
                            result = {
                                "contents": {
                                    "kind": "plaintext",
                                    "value": info["label"] + "\n" + info["definition"],
                                }
                            }
        elif "id" in msg:
            send(id=msg["id"], error={"code": -32601, "message": "Unsupported method"})
            continue
        if "id" in msg:
            send(id=msg["id"], result=result)
