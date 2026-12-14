
# from sentence_transformers import SentenceTransformer
# from qdrant_client import QdrantClient, models

# # 1. Load embedding model
# embedding_model = SentenceTransformer(
#     "sentence-transformers/all-MiniLM-L6-v2"
# )

# # 2. Create local Qdrant database
# client = QdrantClient(path="./qdrant_data")

# collection_name = "career_learning_resources"

# # 3. Create collection if it doesn't exist
# if not client.collection_exists(collection_name):
#     client.create_collection(
#         collection_name=collection_name,
#         vectors_config=models.VectorParams(
#             size=384,
#             distance=models.Distance.COSINE
#         )
#     )

# # 4. Learning resources
# resources = [
#     {
#         "id": 1,
#         "text": "Python programming basics for beginners",
#         "category": "Python"
#     },
#     {
#         "id": 2,
#         "text": "Machine learning algorithms using Python",
#         "category": "Machine Learning"
#     },
#     {
#         "id": 3,
#         "text": "React.js components and frontend development",
#         "category": "React"
#     },
#     {
#         "id": 4,
#         "text": "Node.js and Express REST API development",
#         "category": "Node.js"
#     }
# ]

# # 5. Generate embeddings
# texts = [resource["text"] for resource in resources]
# vectors = embedding_model.encode(texts).tolist()

# # 6. Store vectors in Qdrant
# client.upsert(
#     collection_name=collection_name,
#     points=[
#         models.PointStruct(
#             id=resource["id"],
#             vector=vector,
#             payload=resource
#         )
#         for resource, vector in zip(resources, vectors)
#     ]
# )

# # 7. Search using natural language
# query = "I want to learn ML using Python"

# query_vector = embedding_model.encode(query).tolist()

# results = client.query_points(
#     collection_name=collection_name,
#     query=query_vector,
#     limit=3
# ).points

# print("\nDEBUG: Qdrant Payloads\n")

# for result in results:
#     print("ID:", result.id)
#     print("Payload:", result.payload)
#     print("-" * 40)

# print("\nRelevant Learning Resources:\n")

# for result in results:
#     payload = result.payload or {}

#     resource_text = payload.get(
#         "text",
#         payload.get("title", "Unknown Resource")
#     )

#     print("Resource:", resource_text)
#     print("Category:", payload.get("category", payload.get("skill", "N/A")))
#     print("Similarity:", round(result.score, 4))
#     print("-" * 40)

# client.close()




import pytest
from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient, models


COLLECTION_NAME = "test_learning_resources"


@pytest.fixture(scope="module")
def embedding_model():
    return SentenceTransformer(
        "sentence-transformers/all-MiniLM-L6-v2"
    )


@pytest.fixture
def qdrant_client(tmp_path):
    client = QdrantClient(path=str(tmp_path))

    client.create_collection(
        collection_name=COLLECTION_NAME,
        vectors_config=models.VectorParams(
            size=384,
            distance=models.Distance.COSINE
        )
    )

    yield client

    client.close()


@pytest.fixture
def sample_resources():
    return [
        {
            "id": 1,
            "text": "Python programming basics for beginners",
            "category": "Python"
        },
        {
            "id": 2,
            "text": "Machine learning algorithms using Python",
            "category": "Machine Learning"
        },
        {
            "id": 3,
            "text": "React.js components and frontend development",
            "category": "React"
        },
        {
            "id": 4,
            "text": "Node.js and Express REST API development",
            "category": "Node.js"
        }
    ]


def test_qdrant_collection_creation(qdrant_client):
    assert qdrant_client.collection_exists(COLLECTION_NAME)


def test_store_and_retrieve_vectors(
    qdrant_client,
    embedding_model,
    sample_resources
):
    texts = [resource["text"] for resource in sample_resources]
    vectors = embedding_model.encode(texts).tolist()

    qdrant_client.upsert(
        collection_name=COLLECTION_NAME,
        points=[
            models.PointStruct(
                id=resource["id"],
                vector=vector,
                payload=resource
            )
            for resource, vector in zip(sample_resources, vectors)
        ]
    )

    query = "I want to learn ML using Python"
    query_vector = embedding_model.encode(query).tolist()

    results = qdrant_client.query_points(
        collection_name=COLLECTION_NAME,
        query=query_vector,
        limit=3
    ).points

    assert len(results) == 3
    assert all(result.payload for result in results)
    assert all(result.score is not None for result in results)

    # The machine-learning resource should rank among the top results.
    assert any(
        result.payload.get("category") == "Machine Learning"
        for result in results
    )
