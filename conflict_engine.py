
from datetime import datetime
import sqlite3
import re

from database import get_connection
from semantic_engine import calculate_similarity


def analyze_memory(subject, attribute, value):

    conn = get_connection()
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("""
        SELECT * FROM memories
        WHERE LOWER(subject) = LOWER(?)
        AND LOWER(attribute) = LOWER(?)
        AND status = 'active'
    """, (subject, attribute))

    existing_memories = [dict(row) for row in cursor.fetchall()]
    conn.close()

    if not existing_memories:
        return {
            "decision": "COEXIST",
            "reason": "No existing memory found.",
            "existing": None,
            "similarity": None
        }

    memory = existing_memories[0]
    old_value = memory["value"].strip()
    new_value = value.strip()

    if old_value.lower() == new_value.lower():
        return {
            "decision": "REJECT",
            "reason": "This information is already stored.",
            "existing": memory,
            "similarity": 1.0
        }

    old_versions = re.findall(r'\d+(?:\.\d+)+', old_value)
    new_versions = re.findall(r'\d+(?:\.\d+)+', new_value)

    if old_versions and new_versions:
        similarity = calculate_similarity(old_value, new_value)

        if old_versions[0] == new_versions[0]:
            return {
                "decision": "MODIFY",
                "reason": "The same version was provided with additional or refined information.",
                "existing": memory,
                "similarity": similarity
            }

        return {
            "decision": "REPLACE",
            "reason": "A different version number was detected.",
            "existing": memory,
            "similarity": similarity
        }

    similarity = calculate_similarity(old_value, new_value)

    if similarity >= 0.80:
        return {
            "decision": "MODIFY",
            "reason": "New information is semantically similar to existing memory.",
            "existing": memory,
            "similarity": similarity
        }

    return {
        "decision": "REPLACE",
        "reason": "A different value was provided for the same subject and attribute.",
        "existing": memory,
        "similarity": similarity
    }


def apply_decision(subject, attribute, value, source,
                   decision, existing_id=None):

    valid_decisions = ["REJECT", "COEXIST", "REPLACE", "MODIFY"]

    if decision not in valid_decisions:
        return "Invalid decision."

    conn = get_connection()
    cursor = conn.cursor()
    now = datetime.now().isoformat()

    try:
        if decision == "REJECT":
            return "Memory rejected. Nothing was saved."

        if decision in ["REPLACE", "MODIFY"]:
            if existing_id is None:
                return "Error: Existing memory ID is required."

            cursor.execute("""
                UPDATE memories
                SET status = 'superseded',
                    valid_to = ?
                WHERE id = ? AND status = 'active'
            """, (now, existing_id))

            if cursor.rowcount == 0:
                return "Error: Active memory not found."

        cursor.execute("""
            INSERT INTO memories
            (subject, attribute, value, source,
             created_at, valid_from, status)
            VALUES (?, ?, ?, ?, ?, ?, 'active')
        """, (subject, attribute, value, source, now, now))

        conn.commit()
        return f"Memory successfully saved using {decision}."

    except Exception as error:
        conn.rollback()
        return f"Error: {error}"

    finally:
        conn.close()
