
import sqlite3
import os

os.makedirs("data", exist_ok=True)

conn = sqlite3.connect("data/test_memory.db")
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

# Clear previous test data
cursor.execute("DELETE FROM memories")

# Insert a test memory
cursor.execute("""
    INSERT INTO memories
    (subject, attribute, value, source, created_at, valid_from, status)
    VALUES (?, ?, ?, ?, datetime('now'), datetime('now'), 'active')
""", (
    "Test Server",
    "Programming Language",
    "Python 3.12",
    "Test data"
))

conn.commit()
conn.close()

print("Test database created successfully!")
