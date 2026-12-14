
# from sentence_transformers import SentenceTransformer
# from qdrant_client import QdrantClient, models

# from app.data.learning_resources import LEARNING_RESOURCES


# # Configuration
# COLLECTION_NAME = "career_learning_resources"
# VECTOR_SIZE = 384
# MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

# # Lazy-loaded embedding model
# _embedding_model = None


# def get_embedding_model():
#     global _embedding_model

#     if _embedding_model is None:
#         print("Loading Sentence Transformer model...")

#         _embedding_model = SentenceTransformer(
#             MODEL_NAME,
#             device="cpu"
#         )

#         print("Sentence Transformer model loaded successfully.")

#     return _embedding_model


# # Initialize local Qdrant database
# def get_qdrant_client():
#     return QdrantClient(path="./qdrant_data")


# # Create collection if it doesn't exist
# def initialize_collection(client):
#     if not client.collection_exists(COLLECTION_NAME):
#         client.create_collection(
#             collection_name=COLLECTION_NAME,
#             vectors_config=models.VectorParams(
#                 size=VECTOR_SIZE,
#                 distance=models.Distance.COSINE
#             )
#         )


# # Store learning resources in Qdrant
# def index_learning_resources():
#     client = get_qdrant_client()

#     try:
#         initialize_collection(client)

#         texts = [
#             f"{resource['title']}. "
#             f"{resource['skill']}. "
#             f"{resource['description']}. "
#             f"Difficulty: {resource['level']}"
#             for resource in LEARNING_RESOURCES
#         ]

#         model = get_embedding_model()
#         embeddings = model.encode(texts).tolist()

#         points = [
#             models.PointStruct(
#                 id=resource["id"],
#                 vector=embedding,
#                 payload=resource
#             )
#             for resource, embedding in zip(
#                 LEARNING_RESOURCES,
#                 embeddings
#             )
#         ]

#         client.upsert(
#             collection_name=COLLECTION_NAME,
#             points=points
#         )

#         return len(points)

#     finally:
#         client.close()


# # Retrieve relevant resources
# def retrieve_learning_resources(query: str, limit: int = 5):
#     client = get_qdrant_client()

#     try:
#         initialize_collection(client)

#         model = get_embedding_model()
#         query_embedding = model.encode(query).tolist()

#         results = client.query_points(
#             collection_name=COLLECTION_NAME,
#             query=query_embedding,
#             limit=limit
#         ).points

#         return [
#             {
#                 **result.payload,
#                 "similarity_score": round(result.score, 4)
#             }
#             for result in results
#         ]

#     finally:
#         client.close()



from app.data.learning_resources import LEARNING_RESOURCES


def retrieve_learning_resources(query: str, limit: int = 5):
    """
    Retrieve relevant learning resources using keyword matching.
    No Sentence Transformer or Qdrant required.
    """

    query_words = set(query.lower().split())
    scored_resources = []

    for resource in LEARNING_RESOURCES:
        searchable_text = (
            f"{resource.get('title', '')} "
            f"{resource.get('skill', '')} "
            f"{resource.get('description', '')} "
            f"{resource.get('level', '')}"
        ).lower()

        resource_words = set(searchable_text.split())
        matched_words = query_words.intersection(resource_words)

        score = len(matched_words) / max(len(query_words), 1)

        if score > 0:
            scored_resources.append({
                **resource,
                "similarity_score": round(score, 4)
            })

    scored_resources.sort(
        key=lambda item: item["similarity_score"],
        reverse=True
    )

    return scored_resources[:limit]
