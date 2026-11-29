"""Notes CRUD, always scoped to user_id."""

from app.database import get_conn
from app.services import NotFound


def list_notes(user_id: int, query: str | None = None) -> list[dict]:
    sql = "SELECT id, title, body, created_at, updated_at FROM notes WHERE user_id = ?"
    args: list = [user_id]
    if query:
        sql += " AND (title LIKE ? OR body LIKE ?)"
        args += [f"%{query}%", f"%{query}%"]
    sql += " ORDER BY updated_at DESC, id DESC"
    with get_conn() as conn:
        return [dict(r) for r in conn.execute(sql, args).fetchall()]


def get_note(user_id: int, note_id: int) -> dict:
    with get_conn() as conn:
        row = conn.execute(
            "SELECT id, title, body, created_at, updated_at FROM notes WHERE id = ? AND user_id = ?",
            (note_id, user_id),
        ).fetchone()
    if not row:
        raise NotFound(f"Note {note_id} not found")
    return dict(row)


def create_note(user_id: int, title: str, body: str) -> dict:
    with get_conn() as conn:
        cur = conn.execute("INSERT INTO notes (user_id, title, body) VALUES (?, ?, ?)", (user_id, title, body))
        note_id = cur.lastrowid
    return get_note(user_id, note_id)


def update_note(user_id: int, note_id: int, title: str | None, body: str | None) -> dict:
    current = get_note(user_id, note_id)  # raises NotFound
    with get_conn() as conn:
        conn.execute(
            "UPDATE notes SET title = ?, body = ?, updated_at = datetime('now') WHERE id = ? AND user_id = ?",
            (title if title is not None else current["title"], body if body is not None else current["body"], note_id, user_id),
        )
    return get_note(user_id, note_id)


def delete_note(user_id: int, note_id: int) -> None:
    with get_conn() as conn:
        cur = conn.execute("DELETE FROM notes WHERE id = ? AND user_id = ?", (note_id, user_id))
    if cur.rowcount == 0:
        raise NotFound(f"Note {note_id} not found")
