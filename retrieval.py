
from database import get_all_memories
from semantic_engine import calculate_similarity


def detect_temporal_intent(query):

    query = query.lower()

    historical_keywords = [
        "before", "previously", "earlier",
        "used to", "past", "old version",
        "history", "historical"
    ]

    current_keywords = [
        "currently", "current", "now",
        "latest", "present", "today"
    ]

    if any(word in query for word in historical_keywords):
        return "historical"

    if any(word in query for word in current_keywords):
        return "current"

    return "general"


def retrieve_memories(query, top_k=5, active_only=True):

    memories = get_all_memories()

    if active_only:
        memories = [
            memory for memory in memories
            if memory["status"] == "active"
        ]

    intent = detect_temporal_intent(query)

    results = []

    for memory in memories:

        memory_text = (
            f"{memory['subject']} "
            f"{memory['attribute']} "
            f"{memory['value']}"
        )

        similarity = calculate_similarity(
            query,
            memory_text
        )

        # Add a ranking bonus based on temporal intent
        temporal_bonus = 0.0

        if intent == "historical" and memory["status"] == "superseded":
            temporal_bonus = 0.15

        elif intent == "current" and memory["status"] == "active":
            temporal_bonus = 0.15

        relevance_score = similarity + temporal_bonus

        results.append({
            "id": memory["id"],
            "subject": memory["subject"],
            "attribute": memory["attribute"],
            "value": memory["value"],
            "source": memory["source"],
            "status": memory["status"],
            "similarity": similarity,
            "relevance_score": relevance_score,
            "temporal_intent": intent,
            "created_at": memory["created_at"],
            "valid_from": memory["valid_from"],
            "valid_to": memory["valid_to"]
        })

    results.sort(
        key=lambda item: item["relevance_score"],
        reverse=True
    )

    return results[:top_k]


def search_memories(query, top_k=5):

    results = retrieve_memories(
        query,
        top_k=top_k,
        active_only=False
    )

    if not results:
        print("No memories found.")
        return

    print("\nTEMPORAL-AWARE MEMORY SEARCH")
    print("----------------------------")
    print("Query:", query)

    for result in results:

        print("\nMemory ID:", result["id"])
        print("Subject:", result["subject"])
        print("Attribute:", result["attribute"])
        print("Value:", result["value"])
        print("Source:", result["source"])
        print("Status:", result["status"])
        print("Temporal Intent:", result["temporal_intent"])
        print("Similarity:", round(result["similarity"], 4))
        print("Relevance Score:", round(result["relevance_score"], 4))


if __name__ == "__main__":

    search_memories(
        "What programming language did Server A use before?"
    )
