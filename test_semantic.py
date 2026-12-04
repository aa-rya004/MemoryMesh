
from database import create_table
from conflict_engine import analyze_memory

create_table()

# Test semantic similarity
result = analyze_memory(
    subject="Server A",
    attribute="Programming Language",
    value="The server runs Python version 3.12."
)

print("\nSEMANTIC CONFLICT TEST")
print("Decision:", result["decision"])
print("Reason:", result["reason"])
print("Similarity:", result["similarity"])
print("Existing Memory:", result["existing"])
