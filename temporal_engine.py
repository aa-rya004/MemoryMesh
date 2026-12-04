
from datetime import datetime
from database import get_connection


def get_active_memories(subject=None):

    conn = get_connection()
    conn.row_factory = __import__("sqlite3").Row
    cursor = conn.cursor()

    if subject:
        cursor.execute("""
            SELECT * FROM memories
            WHERE LOWER(subject) = LOWER(?)
            AND status = 'active'
            ORDER BY id DESC
        """, (subject,))
    else:
        cursor.execute("""
            SELECT * FROM memories
            WHERE status = 'active'
            ORDER BY id DESC
        """)

    memories = [dict(row) for row in cursor.fetchall()]

    conn.close()

    return memories


def get_memory_history(subject, attribute):

    conn = get_connection()
    conn.row_factory = __import__("sqlite3").Row
    cursor = conn.cursor()

    cursor.execute("""
        SELECT * FROM memories
        WHERE LOWER(subject) = LOWER(?)
        AND LOWER(attribute) = LOWER(?)
        ORDER BY created_at ASC
    """, (subject, attribute))

    history = [dict(row) for row in cursor.fetchall()]

    conn.close()

    return history


def get_memory_timeline(subject, attribute):

    history = get_memory_history(subject, attribute)

    timeline = []

    for memory in history:

        timeline.append({
            "id": memory["id"],
            "value": memory["value"],
            "source": memory["source"],
            "created_at": memory["created_at"],
            "valid_from": memory["valid_from"],
            "valid_to": memory["valid_to"],
            "status": memory["status"]
        })

    return timeline


def print_memory_timeline(subject, attribute):

    timeline = get_memory_timeline(subject, attribute)

    if not timeline:
        print("No memory history found.")
        return

    print("\nMEMORY TIMELINE")
    print("-------------------------")

    for memory in timeline:

        print("\nMemory ID:", memory["id"])
        print("Value:", memory["value"])
        print("Source:", memory["source"])
        print("Created:", memory["created_at"])
        print("Valid From:", memory["valid_from"])
        print("Valid To:", memory["valid_to"])
        print("Status:", memory["status"])


if __name__ == "__main__":

    print_memory_timeline(
        "Server A",
        "Programming Language"
    )
