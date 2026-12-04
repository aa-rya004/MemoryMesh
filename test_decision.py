
from database import create_table, get_all_memories
from conflict_engine import apply_decision

create_table()

# Replace an existing memory
result = apply_decision(
    subject="Server A",
    attribute="Programming Language",
    value="Python 3.12",
    source="Migration confirmation",
    decision="REPLACE",
    existing_id=1
)

print(result)

# Display all memories
print("\nUpdated Memory Database:")

for memory in get_all_memories():
    print(
        memory["id"],
        memory["subject"],
        memory["value"],
        memory["status"]
    )
