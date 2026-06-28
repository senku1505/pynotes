import sqlite3
from pathlib import Path

DB_PATH = Path.home() / ".pynotes.db"

def get_connection():
    return sqlite3.connect(DB_PATH)

def init_db():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS notes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                tags TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at DATE DEFAULT CURRENT_DATE
            )
        """)

def add_note(title: str, tags: str, content: str):
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO notes (title, tags, content) VALUES (?, ?, ?)",
            (title, tags, content)
        )

def get_notes(tag: str = None):
    with get_connection() as conn:
        if tag:
            # Simple wildcard search for tags
            return conn.execute(
                "SELECT id, title, tags, created_at FROM notes WHERE tags LIKE ?", 
                (f"%{tag}%",)
            ).fetchall()
        return conn.execute("SELECT id, title, tags, created_at FROM notes").fetchall()

def get_note(note_id: int):
    with get_connection() as conn:
        return conn.execute(
            "SELECT title, tags, content FROM notes WHERE id = ?", 
            (note_id,)
        ).fetchone()

def update_note(note_id: int, title: str, tags: str, content: str):
    with get_connection() as conn:
        conn.execute(
            "UPDATE notes SET title = ?, tags = ?, content = ? WHERE id = ?",
            (title, tags, content, note_id)
        )