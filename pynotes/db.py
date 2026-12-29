import sqlite3
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path

DB_PATH = Path.home() / ".pynotes.db"


@contextmanager
def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        with conn:  # commits on success, rolls back on error
            yield conn
    finally:
        conn.close()


def _now() -> str:
    # Local time, so a journal entry carries the date its author saw.
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def init_db():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS notes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                tags TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at DATE DEFAULT CURRENT_DATE,
                updated_at TEXT
            )
        """)
        # Databases created by 0.1.x have no updated_at column.
        columns = {row["name"] for row in conn.execute("PRAGMA table_info(notes)")}
        if "updated_at" not in columns:
            conn.execute("ALTER TABLE notes ADD COLUMN updated_at TEXT")


def add_note(title: str, tags: str, content: str) -> int:
    now = _now()
    with get_connection() as conn:
        cursor = conn.execute(
            "INSERT INTO notes (title, tags, content, created_at, updated_at) "
            "VALUES (?, ?, ?, ?, ?)",
            (title, tags, content, now, now),
        )
        return cursor.lastrowid


def _has_tag(note, tag: str) -> bool:
    return tag in (t.strip().casefold() for t in note["tags"].split(","))


def get_notes(tag: str | None = None):
    """Return all notes, newest first, optionally only those with exactly this tag."""
    with get_connection() as conn:
        notes = conn.execute("SELECT * FROM notes ORDER BY id DESC").fetchall()
    tag = (tag or "").strip().casefold()
    if tag:
        notes = [note for note in notes if _has_tag(note, tag)]
    return notes


def search_notes(terms: list[str]):
    """Return notes containing every term in their title, tags or content."""
    # Matched in Python because SQLite only ignores case for ASCII letters.
    terms = [term.casefold() for term in terms]
    matches = []
    for note in get_notes():
        text = "\n".join((note["title"], note["tags"], note["content"])).casefold()
        if all(term in text for term in terms):
            matches.append(note)
    return matches


def get_note(note_id: int):
    with get_connection() as conn:
        return conn.execute("SELECT * FROM notes WHERE id = ?", (note_id,)).fetchone()


def update_note(note_id: int, title: str, tags: str, content: str):
    with get_connection() as conn:
        conn.execute(
            "UPDATE notes SET title = ?, tags = ?, content = ?, updated_at = ? WHERE id = ?",
            (title, tags, content, _now(), note_id),
        )


def delete_note(note_id: int):
    with get_connection() as conn:
        conn.execute("DELETE FROM notes WHERE id = ?", (note_id,))
