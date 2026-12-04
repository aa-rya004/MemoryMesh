
from database import create_table, add_memory, get_all_memories

create_table()

add_memory(
    "Server A",
    "Programming Language",
    "Python 3.10",
    "User input"
)

print(get_all_memories())
