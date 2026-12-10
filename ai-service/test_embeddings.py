
from sentence_transformers import SentenceTransformer

# Load a lightweight Hugging Face embedding model
model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")

sentences = [
    "Learn Python programming for beginners",
    "Machine learning with Python",
    "React.js frontend development",
    "Building REST APIs using Node.js"
]

# Convert sentences into numerical vectors
embeddings = model.encode(sentences)

print("Number of sentences:", len(sentences))
print("Embedding shape:", embeddings.shape)

# Compare semantic similarity
similarities = model.similarity(embeddings, embeddings)

print("\nSimilarity Matrix:\n")

for i, sentence in enumerate(sentences):
    print(f"\n{sentence}")
    for j, other_sentence in enumerate(sentences):
        print(
            f"  vs {other_sentence}: "
            f"{similarities[i][j].item():.4f}"
        )
