
from database import create_table, add_memory
from conflict_engine import analyze_memory

create_table()

# Test 1: New information
result = analyze_memory(
    "Server B",
    "Programming Language",
    "Python 3.11"
)
print("\nTEST 1: New Memory")
print(result)

# Test 2: Conflicting information
result = analyze_memory(
    "Server A",
    "Programming Language",
    "Python 3.12"
)
print("\nTEST 2: Conflict")
print(result)

# Test 3: Duplicate information
result = analyze_memory(
    "Server A",
    "Programming Language",
    "Python 3.10"
)
print("\nTEST 3: Duplicate")
print(result)
