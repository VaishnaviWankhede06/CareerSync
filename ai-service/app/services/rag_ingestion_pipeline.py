
from pathlib import Path

from app.services.document_ingestion import ingest_single_document
from app.services.rag_embedding_service import generate_chunk_embeddings
from app.services.rag_vector_store import store_document_chunks


def run_rag_ingestion(file_path: Path, user_id: str):
    """Ingest one document for one authenticated user."""

    chunks = ingest_single_document(file_path, user_id)

    if not chunks:
        return {
            "documents": 0,
            "chunks": 0,
            "stored": 0
        }

    embedded_chunks = generate_chunk_embeddings(chunks)

    stored_count = store_document_chunks(embedded_chunks)

    return {
        "documents": 1,
        "chunks": len(chunks),
        "stored": stored_count
    }
