"""User lookups and creation."""

from app.database import get_conn
from app.services import Conflict


def create_user(email: str, password_hash: str) -> dict:
    with get_conn() as conn:
        if conn.execute("SELECT 1 FROM users WHERE email = ?", (email,)).fetchone():
            raise Conflict("Email already registered")
        cur = conn.execute("INSERT INTO users (email, password_hash) VALUES (?, ?)", (email, password_hash))
        return {"id": cur.lastrowid, "email": email}


def get_user_by_email(email: str) -> dict | None:
    with get_conn() as conn:
        row = conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
        return dict(row) if row else None
