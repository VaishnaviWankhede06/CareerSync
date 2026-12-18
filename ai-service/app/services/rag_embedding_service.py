
from app.services.roadmap_retrieval_service import (
    get_embedding_model
)



def generate_chunk_embeddings(chunks: list[dict]):
    """
    Generate embeddings for document chunks.
    """

    if not chunks:
        return []

    model = get_embedding_model()

    texts = [
        chunk["content"]
        for chunk in chunks
    ]

    embeddings = model.encode(
        texts,
        normalize_embeddings=True,
        show_progress_bar=False
    )

    if hasattr(embeddings, "tolist"):
        embeddings = embeddings.tolist()

    embedded_chunks = []

    for chunk, embedding in zip(chunks, embeddings):
        embedded_chunks.append({
            **chunk,
            "embedding": embedding
        })

    return embedded_chunks
