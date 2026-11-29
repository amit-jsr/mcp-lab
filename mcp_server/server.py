"""MCP server exposing Notely notes (stdio transport).

Run:      python -m mcp_server.server
Inspect:  npx @modelcontextprotocol/inspector python -m mcp_server.server

stdout carries the protocol in stdio mode: never print() here, log to stderr.
Stage 1 hardcodes the user via MCP_USER_ID (default 1); real auth comes in Stage 6.
"""

import logging
import os
import sys

from mcp.server.fastmcp import FastMCP

from app.services import NotFound, notes as notes_service
from app.database import init_db

logging.basicConfig(stream=sys.stderr, level=logging.INFO)

USER_ID = int(os.getenv("MCP_USER_ID", "1"))

mcp = FastMCP("notely")


@mcp.tool()
def search_notes(query: str = "") -> list[dict]:
    """Search the user's notes by text in the title or body.

    Use this to find notes about a topic. An empty query lists all notes,
    newest first. Returns id, title, body and timestamps for each match.
    """
    return notes_service.list_notes(USER_ID, query or None)


@mcp.tool()
def get_note(note_id: int) -> dict:
    """Get one note by its numeric id (as returned by search_notes)."""
    try:
        return notes_service.get_note(USER_ID, note_id)
    except NotFound as e:
        # Raising makes FastMCP return isError=true with this message,
        # which the model can read and act on (e.g. search again).
        raise ValueError(f"{e}. Use search_notes to find valid ids.") from e


@mcp.tool()
def create_note(title: str, body: str = "") -> dict:
    """Create a new note with a title and optional body. Returns the saved note."""
    if not title.strip():
        raise ValueError("title must not be empty")
    return notes_service.create_note(USER_ID, title.strip(), body)


@mcp.resource("notes://all")
def all_notes() -> str:
    """Every note as one markdown document."""
    notes = notes_service.list_notes(USER_ID)
    return "\n\n".join(f"# {n['title']} (id {n['id']})\n{n['body']}" for n in notes) or "No notes yet."


@mcp.prompt()
def summarize_notes(topic: str) -> str:
    """Ask the model to summarize what the user wrote about a topic."""
    return (
        f"Use the search_notes tool to find my notes about '{topic}', "
        "then summarize them in a few bullet points and cite note ids."
    )


if __name__ == "__main__":
    init_db()
    mcp.run()  # stdio
