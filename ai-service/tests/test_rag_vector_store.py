
from types import SimpleNamespace

from app.services import rag_vector_store


class MockClient:
    def __init__(self):
        self.points = []
        self.created = False
        self.scroll_records = []

    def get_collections(self):
        class Result:
            collections = []

        return Result()

    def create_collection(self, **kwargs):
        self.created = True

    def upsert(self, collection_name, points):
        self.points = points

    def scroll(self, **kwargs):
        return self.scroll_records, None


def test_store_document_chunks(monkeypatch):
    mock_client = MockClient()

    monkeypatch.setattr(
        rag_vector_store,
        "get_qdrant_client",
        lambda: mock_client
    )

    chunks = [
        {
            "content": "React is a JavaScript library.",
            "source": "react_fundamentals.txt",
            "chunk_index": 0,
            "embedding": [0.1] * 384
        }
    ]

    result = rag_vector_store.store_document_chunks(chunks)

    assert result == 1
    assert mock_client.created is True
    assert len(mock_client.points) == 1
    assert mock_client.points[0].payload["source"] == "react_fundamentals.txt"


def test_store_empty_chunks():
    result = rag_vector_store.store_document_chunks([])
    assert result == 0


def test_get_document_chunks(monkeypatch):
    mock_client = MockClient()

    mock_client.scroll_records = [
        SimpleNamespace(
            payload={
                "content": "Second chunk",
                "source": "company.pdf",
                "chunk_index": 1
            }
        ),
        SimpleNamespace(
            payload={
                "content": "First chunk",
                "source": "company.pdf",
                "chunk_index": 0
            }
        )
    ]

    monkeypatch.setattr(
        rag_vector_store,
        "get_qdrant_client",
        lambda: mock_client
    )

    result = rag_vector_store.get_document_chunks("company.pdf")

    assert len(result) == 2
    assert result[0]["chunk_index"] == 0
    assert result[1]["chunk_index"] == 1
    assert result[0]["content"] == "First chunk"
    assert result[1]["content"] == "Second chunk"


def test_get_document_chunks_unknown_document(monkeypatch):
    mock_client = MockClient()

    monkeypatch.setattr(
        rag_vector_store,
        "get_qdrant_client",
        lambda: mock_client
    )

    result = rag_vector_store.get_document_chunks("unknown.pdf")

    assert result == []


def test_get_document_chunks_empty_source(monkeypatch):
    monkeypatch.setattr(
        rag_vector_store,
        "get_qdrant_client",
        lambda: None
    )

    result = rag_vector_store.get_document_chunks("")

    assert result == []
