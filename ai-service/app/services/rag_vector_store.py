# from qdrant_client import QdrantClient, models
# from app.services.roadmap_retrieval_service import get_qdrant_client
# import uuid
# from app.services.roadmap_retrieval_service import (
#     get_qdrant_client,
#     get_embedding_model
# )

# COLLECTION_NAME = "career_rag_documents"
# VECTOR_SIZE = 384

# def search_similar_chunks(query: str, limit: int = 5):
#     """
#     Retrieve relevant document chunks from Qdrant.
#     """

#     if not query.strip():
#         return []

#     client = get_qdrant_client()

#     initialize_rag_collection()

#     model = get_embedding_model()

#     query_embedding = model.encode(
#         query,
#         normalize_embeddings=True
#     )

#     if hasattr(query_embedding, "tolist"):
#         query_embedding = query_embedding.tolist()

#     results = client.query_points(
#         collection_name=COLLECTION_NAME,
#         query=query_embedding,
#         limit=limit,
#         with_payload=True
#     ).points

#     SIMILARITY_THRESHOLD = 0.25

#     results = [
#         point
#         for point in results
#         if point.score >= SIMILARITY_THRESHOLD
#     ]

#     return [
#         {
#             "content": point.payload["content"],
#             "source": point.payload["source"],
#             "chunk_index": point.payload["chunk_index"],
#             "score": point.score
#         }
#         for point in results
#     ]

# def initialize_rag_collection():
#     """
#     Create a separate Qdrant collection for RAG documents.
#     """

#     client = get_qdrant_client()

#     collections = client.get_collections().collections

#     collection_exists = any(
#         collection.name == COLLECTION_NAME
#         for collection in collections
#     )

#     if not collection_exists:
#         client.create_collection(
#             collection_name=COLLECTION_NAME,
#             vectors_config=models.VectorParams(
#                 size=VECTOR_SIZE,
#                 distance=models.Distance.COSINE
#             )
#         )

#     return COLLECTION_NAME

# def store_document_chunks(embedded_chunks: list[dict]):
#     """
#     Store embedded document chunks in Qdrant.
#     """

#     if not embedded_chunks:
#         return 0

#     client = get_qdrant_client()

#     initialize_rag_collection()

#     points = []

#     for index, chunk in enumerate(embedded_chunks):
#         points.append(
#             models.PointStruct(
#                 id=str(uuid.uuid5(
#                    uuid.NAMESPACE_URL,
#                    f"{chunk['source']}:{chunk['chunk_index']}"
#                 )),
#                 vector=chunk["embedding"],
#                 payload={
#                     "content": chunk["content"],
#                     "source": chunk["source"],
#                     "chunk_index": chunk["chunk_index"]
#                 }
#             )
#         )

#     client.upsert(
#         collection_name=COLLECTION_NAME,
#         points=points
#     )

#     return len(points)




from qdrant_client import models
import uuid

from app.services.roadmap_retrieval_service import (
    get_qdrant_client,
    get_embedding_model
)

COLLECTION_NAME = "career_rag_documents"
VECTOR_SIZE = 384
SIMILARITY_THRESHOLD = 0.25


def initialize_rag_collection():
    """Create a separate Qdrant collection for RAG documents."""

    client = get_qdrant_client()

    collections = client.get_collections().collections

    collection_exists = any(
        collection.name == COLLECTION_NAME
        for collection in collections
    )

    if not collection_exists:
        client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=models.VectorParams(
                size=VECTOR_SIZE,
                distance=models.Distance.COSINE
            )
        )

    return COLLECTION_NAME



def store_document_chunks(embedded_chunks: list[dict]):
    """Store document chunks separately for each user."""

    if not embedded_chunks:
        return 0

    client = get_qdrant_client()
    initialize_rag_collection()

    points = []

    for chunk in embedded_chunks:
        user_id = chunk.get("user_id")

        if not user_id:
            raise ValueError("User ID is required for document storage.")

        points.append(
            models.PointStruct(
                id=str(uuid.uuid5(
                    uuid.NAMESPACE_URL,
                    f"{user_id}:{chunk['source']}:{chunk['chunk_index']}"
                )),
                vector=chunk["embedding"],
                payload={
                    "content": chunk["content"],
                    "source": chunk["source"],
                    "chunk_index": chunk["chunk_index"],
                    "user_id": user_id
                }
            )
        )

    client.upsert(
        collection_name=COLLECTION_NAME,
        points=points
    )

    return len(points)


def search_similar_chunks(
    query: str,
    limit: int = 5,
    source: str | None = None,
    user_id: str | None = None
):
    """Search document chunks belonging only to the authenticated user."""

    if not query.strip():
        return []

    if not user_id:
        raise ValueError("User ID is required for document search.")

    client = get_qdrant_client()
    initialize_rag_collection()

    model = get_embedding_model()

    query_embedding = model.encode(
        query,
        normalize_embeddings=True
    )

    if hasattr(query_embedding, "tolist"):
        query_embedding = query_embedding.tolist()

    conditions = [
        models.FieldCondition(
            key="user_id",
            match=models.MatchValue(value=user_id)
        )
    ]

    if source:
        conditions.append(
            models.FieldCondition(
                key="source",
                match=models.MatchValue(value=source)
            )
        )

    search_filter = models.Filter(must=conditions)

    results = client.query_points(
        collection_name=COLLECTION_NAME,
        query=query_embedding,
        query_filter=search_filter,
        limit=limit,
        with_payload=True
    ).points

    return [
        {
            "content": point.payload["content"],
            "source": point.payload["source"],
            "chunk_index": point.payload["chunk_index"],
            "score": point.score
        }
        for point in results
        if point.score >= SIMILARITY_THRESHOLD
    ]



def get_document_chunks(source: str, user_id: str):
    """Retrieve document chunks belonging to one user only."""

    if not source.strip() or not user_id:
        return []

    client = get_qdrant_client()
    initialize_rag_collection()

    document_filter = models.Filter(
        must=[
            models.FieldCondition(
                key="source",
                match=models.MatchValue(value=source)
            ),
            models.FieldCondition(
                key="user_id",
                match=models.MatchValue(value=user_id)
            )
        ]
    )

    all_chunks = []
    offset = None

    while True:
        records, next_offset = client.scroll(
            collection_name=COLLECTION_NAME,
            scroll_filter=document_filter,
            limit=100,
            offset=offset,
            with_payload=True,
            with_vectors=False
        )

        all_chunks.extend(records)

        if next_offset is None:
            break

        offset = next_offset

    all_chunks.sort(
        key=lambda point: point.payload["chunk_index"]
    )

    return [
        {
            "content": point.payload["content"],
            "source": point.payload["source"],
            "chunk_index": point.payload["chunk_index"]
        }
        for point in all_chunks
    ]
