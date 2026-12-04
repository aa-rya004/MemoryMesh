
import sqlite3
import os
from datetime import datetime

DB_NAME = "data/memory.db"


def get_connection():
    # Create the data folder if it doesn't exist
    os.makedirs("data", exist_ok=True)

    return sqlite3.connect(DB_NAME)


def create_table():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS memories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            subject TEXT NOT NULL,
            attribute TEXT NOT NULL,
            value TEXT NOT NULL,
            source TEXT,
            created_at TEXT NOT NULL,
            valid_from TEXT,
            valid_to TEXT,
            status TEXT DEFAULT 'active'
        )
    """)

    conn.commit()
    conn.close()


def add_memory(subject, attribute, value, source):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO memories
        (subject, attribute, value, source, created_at, valid_from)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        subject,
        attribute,
        value,
        source,
        datetime.now().isoformat(),
        datetime.now().isoformat()
    ))

    conn.commit()
    conn.close()


def get_all_memories():
    conn = get_connection()
    conn.row_factory = sqlite3.Row

    cursor = conn.cursor()
    cursor.execute("SELECT * FROM memories ORDER BY id DESC")

    memories = [dict(row) for row in cursor.fetchall()]

    conn.close()
    return memories
