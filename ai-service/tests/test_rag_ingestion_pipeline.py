from app.services import rag_ingestion_pipeline


def test_run_rag_ingestion(monkeypatch):

    chunks = [
        {
            "content": "React is a JavaScript library.",
            "source": "react_fundamentals.txt",
            "chunk_index": 0
        },
        {
            "content": "React uses reusable components.",
            "source": "react_fundamentals.txt",
            "chunk_index": 1
        }
    ]

    embedded_chunks = [
        {**chunk, "embedding": [0.1] * 384}
        for chunk in chunks
    ]

    monkeypatch.setattr(
        rag_ingestion_pipeline,
        "ingest_documents",
        lambda: chunks
    )

    monkeypatch.setattr(
        rag_ingestion_pipeline,
        "generate_chunk_embeddings",
        lambda data: embedded_chunks
    )

    monkeypatch.setattr(
        rag_ingestion_pipeline,
        "store_document_chunks",
        lambda data: len(data)
    )

    result = rag_ingestion_pipeline.run_rag_ingestion()

    assert result["documents"] == 1
    assert result["chunks"] == 2
    assert result["stored"] == 2


def test_empty_ingestion(monkeypatch):

    monkeypatch.setattr(
        rag_ingestion_pipeline,
        "ingest_documents",
        lambda: []
    )

    result = rag_ingestion_pipeline.run_rag_ingestion()

    assert result == {
        "documents": 0,
        "chunks": 0,
        "stored": 0
    }