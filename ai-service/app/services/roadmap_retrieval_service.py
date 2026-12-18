
from pathlib import Path

from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient, models

from app.data.learning_resources import LEARNING_RESOURCES


# Configuration
COLLECTION_NAME = "career_learning_resources"
VECTOR_SIZE = 384
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
SIMILARITY_THRESHOLD = 0.40
# Store Qdrant data inside ai-service/qdrant_data
QDRANT_PATH = Path(__file__).resolve().parents[2] / "qdrant_data"

# Lazy-loaded singleton instances
_embedding_model = None
_qdrant_client = None
_resources_indexed = False


def get_embedding_model():
    """Load the embedding model only once."""

    global _embedding_model

    if _embedding_model is None:
        print("Loading Sentence Transformer model...")

        _embedding_model = SentenceTransformer(
            MODEL_NAME,
            device="cpu"
        )

        print("Sentence Transformer model loaded successfully.")

    return _embedding_model


def get_qdrant_client():
    """Create and reuse one persistent local Qdrant client."""

    global _qdrant_client

    if _qdrant_client is None:
        QDRANT_PATH.mkdir(parents=True, exist_ok=True)

        _qdrant_client = QdrantClient(
            path=str(QDRANT_PATH)
        )

    return _qdrant_client


def initialize_collection(client):
    """Create the vector collection if it does not exist."""

    if not client.collection_exists(COLLECTION_NAME):
        client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=models.VectorParams(
                size=VECTOR_SIZE,
                distance=models.Distance.COSINE
            )
        )

        print(f"Qdrant collection '{COLLECTION_NAME}' created.")


def index_learning_resources():
    """Convert learning resources into embeddings and store them."""

    global _resources_indexed

    if _resources_indexed:
        return len(LEARNING_RESOURCES)

    if not LEARNING_RESOURCES:
        return 0

    client = get_qdrant_client()
    initialize_collection(client)

    model = get_embedding_model()

    texts = [
        (
            f"Title: {resource['title']}. "
            f"Skill: {resource['skill']}. "
            f"Description: {resource['description']}. "
            f"Difficulty: {resource['level']}."
        )
        for resource in LEARNING_RESOURCES
    ]

    embeddings = model.encode(
        texts,
        normalize_embeddings=True,
        show_progress_bar=False
    ).tolist()

    points = [
        models.PointStruct(
            id=resource["id"],
            vector=embedding,
            payload=resource
        )
        for resource, embedding in zip(
            LEARNING_RESOURCES,
            embeddings
        )
    ]

    client.upsert(
        collection_name=COLLECTION_NAME,
        points=points,
        wait=True
    )

    _resources_indexed = True

    print(f"Indexed {len(points)} learning resources in Qdrant.")

    return len(points)


# def retrieve_learning_resources(query: str, limit: int = 5):
#     """
#     Retrieve learning resources using semantic similarity.
#     """

#     if not query or not query.strip():
#         return []

#     if limit <= 0:
#         return []

#     # Make sure resources are indexed before searching
#     index_learning_resources()

#     model = get_embedding_model()
#     client = get_qdrant_client()

#     query_embedding = model.encode(
#         query,
#         normalize_embeddings=True
#     ).tolist()

#     results = client.query_points(
#         collection_name=COLLECTION_NAME,
#         query=query_embedding,
#         limit=limit,
#         with_payload=True
#     ).points

#     return [
#         {
#             **result.payload,
#             "similarity_score": round(result.score, 4)
#         }
#         for result in results
#         if result.payload is not None
#     ]




def retrieve_learning_resources(query: str, limit: int = 5):
    """
    Retrieve relevant learning resources using semantic similarity.
    """

    if not query or not query.strip():
        return []

    if limit <= 0:
        return []

    index_learning_resources()

    model = get_embedding_model()
    client = get_qdrant_client()

    query_embedding = model.encode(
        query,
        normalize_embeddings=True
    ).tolist()

    results = client.query_points(
        collection_name=COLLECTION_NAME,
        query=query_embedding,
        limit=limit,
        with_payload=True
    ).points

    relevant_resources = []

    for result in results:
        if result.payload is None:
            continue

        if result.score < SIMILARITY_THRESHOLD:
            continue

        relevant_resources.append({
            **result.payload,
            "similarity_score": round(result.score, 4)
        })

    return relevant_resources
