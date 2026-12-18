
from app.services.rag_embedding_service import (
    generate_chunk_embeddings
)


class MockEmbeddingModel:

    def encode(self, texts, **kwargs):
        return [
            [0.1] * 384
            for _ in texts
        ]


def test_generate_chunk_embeddings(monkeypatch):

    from app.services import rag_embedding_service

    monkeypatch.setattr(
        rag_embedding_service,
        "get_embedding_model",
        lambda: MockEmbeddingModel()
    )

    chunks = [
        {
            "content": "React is a JavaScript library.",
            "source": "react_fundamentals.txt",
            "chunk_index": 0
        }
    ]

    result = generate_chunk_embeddings(chunks)

    assert len(result) == 1
    assert len(result[0]["embedding"]) == 384
    assert result[0]["content"] == chunks[0]["content"]
    assert result[0]["source"] == chunks[0]["source"]


def test_empty_chunks():

    result = generate_chunk_embeddings([])

    assert result == []
