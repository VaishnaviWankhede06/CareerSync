
# from sentence_transformers import SentenceTransformer

# # Load a lightweight Hugging Face embedding model
# model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")

# sentences = [
#     "Learn Python programming for beginners",
#     "Machine learning with Python",
#     "React.js frontend development",
#     "Building REST APIs using Node.js"
# ]

# # Convert sentences into numerical vectors
# embeddings = model.encode(sentences)

# print("Number of sentences:", len(sentences))
# print("Embedding shape:", embeddings.shape)

# # Compare semantic similarity
# similarities = model.similarity(embeddings, embeddings)

# print("\nSimilarity Matrix:\n")

# for i, sentence in enumerate(sentences):
#     print(f"\n{sentence}")
#     for j, other_sentence in enumerate(sentences):
#         print(
#             f"  vs {other_sentence}: "
#             f"{similarities[i][j].item():.4f}"
#         )



import pytest
from sentence_transformers import SentenceTransformer


@pytest.fixture(scope="module")
def embedding_model():
    return SentenceTransformer(
        "sentence-transformers/all-MiniLM-L6-v2"
    )


def test_embedding_generation(embedding_model):
    sentences = [
        "Learn Python programming for beginners",
        "Machine learning with Python",
        "React.js frontend development",
        "Building REST APIs using Node.js"
    ]

    embeddings = embedding_model.encode(sentences)

    # Verify vector dimensions
    assert embeddings.shape == (4, 384)


def test_similarity_matrix(embedding_model):
    sentences = [
        "Learn Python programming for beginners",
        "Machine learning with Python",
        "React.js frontend development",
        "Building REST APIs using Node.js"
    ]

    embeddings = embedding_model.encode(sentences)
    similarities = embedding_model.similarity(
        embeddings,
        embeddings
    )

    # Verify similarity matrix dimensions
    assert similarities.shape == (4, 4)

    # Each sentence should have maximum similarity with itself
    for i in range(len(sentences)):
        assert similarities[i][i].item() == pytest.approx(1.0, abs=0.01)