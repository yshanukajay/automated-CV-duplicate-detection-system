"""SQLite database connection and schema management."""

import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

from app.config import DB_PATH


def init_db(db_path: Path = DB_PATH) -> None:
    """Create database tables if they do not exist."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(db_path) as conn:
        conn.execute("PRAGMA foreign_keys = ON;")
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS cvs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                filename TEXT NOT NULL,
                stored_filename TEXT NOT NULL,
                file_type TEXT NOT NULL,
                file_size INTEGER NOT NULL,
                file_hash TEXT NOT NULL,
                raw_text TEXT NOT NULL,
                normalized_text TEXT NOT NULL,
                candidate_name TEXT,
                email TEXT,
                phone TEXT,
                links TEXT NOT NULL DEFAULT '[]',
                skills TEXT NOT NULL DEFAULT '[]',
                word_count INTEGER NOT NULL DEFAULT 0,
                uploaded_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS similarity_pairs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                cv_a_id INTEGER NOT NULL,
                cv_b_id INTEGER NOT NULL,
                similarity_score REAL NOT NULL,
                risk_level TEXT NOT NULL,
                is_flagged INTEGER NOT NULL DEFAULT 0,
                match_reasons TEXT NOT NULL DEFAULT '[]',
                review_status TEXT NOT NULL DEFAULT 'pending',
                reviewer_notes TEXT DEFAULT '',
                analyzed_at TEXT NOT NULL,
                FOREIGN KEY (cv_a_id) REFERENCES cvs(id) ON DELETE CASCADE,
                FOREIGN KEY (cv_b_id) REFERENCES cvs(id) ON DELETE CASCADE,
                UNIQUE(cv_a_id, cv_b_id)
            );
            """
        )
        conn.commit()


@contextmanager
def get_connection(db_path: Path = DB_PATH) -> Iterator[sqlite3.Connection]:
    """Yield a SQLite connection with row_factory and foreign keys enabled."""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()
