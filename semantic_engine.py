
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

# Load the previously downloaded model from local cache
model = SentenceTransformer(
    "all-MiniLM-L6-v2",
    local_files_only=False
)


def calculate_similarity(sentence1, sentence2):

    embeddings = model.encode([sentence1, sentence2])

    similarity = cosine_similarity(
        [embeddings[0]],
        [embeddings[1]]
    )[0][0]

    return float(similarity)


if __name__ == "__main__":

    sentence1 = "I work as a software developer."
    sentence2 = "My job is software development."

    score = calculate_similarity(sentence1, sentence2)

    print("Sentence 1:", sentence1)
    print("Sentence 2:", sentence2)
    print("Similarity Score:", round(score, 4))
