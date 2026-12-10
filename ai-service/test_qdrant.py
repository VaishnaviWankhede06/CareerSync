
from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient, models

# 1. Load embedding model
embedding_model = SentenceTransformer(
    "sentence-transformers/all-MiniLM-L6-v2"
)

# 2. Create local Qdrant database
client = QdrantClient(path="./qdrant_data")

collection_name = "career_learning_resources"

# 3. Create collection if it doesn't exist
if not client.collection_exists(collection_name):
    client.create_collection(
        collection_name=collection_name,
        vectors_config=models.VectorParams(
            size=384,
            distance=models.Distance.COSINE
        )
    )

# 4. Learning resources
resources = [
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

# 5. Generate embeddings
texts = [resource["text"] for resource in resources]
vectors = embedding_model.encode(texts).tolist()

# 6. Store vectors in Qdrant
client.upsert(
    collection_name=collection_name,
    points=[
        models.PointStruct(
            id=resource["id"],
            vector=vector,
            payload=resource
        )
        for resource, vector in zip(resources, vectors)
    ]
)

# 7. Search using natural language
query = "I want to learn ML using Python"

query_vector = embedding_model.encode(query).tolist()

results = client.query_points(
    collection_name=collection_name,
    query=query_vector,
    limit=3
).points

print("\nRelevant Learning Resources:\n")

for result in results:
    print("Resource:", result.payload["text"])
    print("Category:", result.payload["category"])
    print("Similarity:", round(result.score, 4))
    print("-" * 40)

client.close()
