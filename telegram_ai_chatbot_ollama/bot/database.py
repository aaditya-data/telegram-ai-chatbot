"""SQLite storage for recent per-user conversation history."""
import sqlite3
from pathlib import Path
from typing import Dict, List

DB_PATH = Path(__file__).resolve().parent.parent / "chat_history.db"

def connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def initialize_database():
    with connect() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                telegram_user_id INTEGER NOT NULL,
                role TEXT NOT NULL CHECK(role IN ('user', 'assistant')),
                content TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_messages_user_id_id
            ON messages(telegram_user_id, id)
        """)

def add_message(user_id: int, role: str, content: str):
    with connect() as conn:
        conn.execute(
            "INSERT INTO messages (telegram_user_id, role, content) VALUES (?, ?, ?)",
            (user_id, role, content),
        )

def get_recent_messages(user_id: int, limit: int = 20) -> List[Dict[str, str]]:
    with connect() as conn:
        rows = conn.execute(
            """SELECT role, content FROM (
                   SELECT id, role, content
                   FROM messages
                   WHERE telegram_user_id = ?
                   ORDER BY id DESC
                   LIMIT ?
               ) ORDER BY id ASC""",
            (user_id, limit),
        ).fetchall()
    return [{"role": row["role"], "content": row["content"]} for row in rows]

def clear_user_history(user_id: int):
    with connect() as conn:
        conn.execute("DELETE FROM messages WHERE telegram_user_id = ?", (user_id,))
