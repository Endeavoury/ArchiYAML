"""Opt-in local stdio MCP writer, isolated from the HTTP server."""

from mcp.server import MCPServer
from mcp.types import ToolAnnotations

from .store import history, rename


def editor(path):
    server = MCPServer("archiyaml-editor")
    previews = set()

    @server.tool(annotations=ToolAnnotations(read_only_hint=True))
    def revisions() -> dict:
        """Show the latest twenty revisions for this workspace."""
        return {"items": history(path)[:20]}

    @server.tool(annotations=ToolAnnotations(read_only_hint=True))
    def preview_rename(id: str, title: str, revision: int) -> dict:
        """Preview an element rename against the current revision."""
        result = rename(path, id, title, revision)
        previews.clear()
        previews.add((id, title, revision))
        return result

    @server.tool(
        annotations=ToolAnnotations(read_only_hint=False, destructive_hint=True)
    )
    def apply_rename(id: str, title: str, revision: int, confirm: bool) -> dict:
        """Commit the last preview after explicit user confirmation."""
        if not confirm or (id, title, revision) not in previews:
            raise ValueError("Preview the exact edit and request confirmation first")
        previews.clear()
        return rename(path, id, title, revision, True)

    return server
