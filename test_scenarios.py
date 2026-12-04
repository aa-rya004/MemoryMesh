
import database

# Use the separate testing database
database.DB_NAME = "data/test_memory.db"

from conflict_engine import analyze_memory

tests = [
    {
        "name": "Exact Duplicate",
        "subject": "Test Server",
        "attribute": "Programming Language",
        "value": "Python 3.12"
    },
    {
        "name": "Similar Information",
        "subject": "Test Server",
        "attribute": "Programming Language",
        "value": "Server uses Python version 3.12"
    },
    {
        "name": "Changed Version",
        "subject": "Test Server",
        "attribute": "Programming Language",
        "value": "Python 3.13"
    },
    {
        "name": "Additional Information",
        "subject": "Test Server",
        "attribute": "Operating System",
        "value": "Windows 11"
    }
]

for test in tests:

    result = analyze_memory(
        test["subject"],
        test["attribute"],
        test["value"]
    )

    print("\nTEST:", test["name"])
    print("Incoming:", test["value"])
    print("Decision:", result["decision"])
    print("Reason:", result["reason"])
    print("Similarity:", result["similarity"])
