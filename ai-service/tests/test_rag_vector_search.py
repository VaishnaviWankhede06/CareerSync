from app.services import rag_vector_store


class MockEmbeddingModel:
    def encode(self, query, **kwargs):
        return [0.1] * 384


class MockPoint:
    def __init__(self):
        self.payload = {
            "content": "React is a JavaScript library.",
            "source": "react_fundamentals.txt",
            "chunk_index": 0
        }
        self.score = 0.95


class MockQueryResult:
    points = [MockPoint()]


class MockClient:
    def query_points(self, **kwargs):
        return MockQueryResult()


def test_search_similar_chunks(monkeypatch):
    mock_client = MockClient()

    monkeypatch.setattr(
        rag_vector_store,
        "get_qdrant_client",
        lambda: mock_client
    )

    monkeypatch.setattr(
        rag_vector_store,
        "get_embedding_model",
        lambda: MockEmbeddingModel()
    )

    monkeypatch.setattr(
        rag_vector_store,
        "initialize_rag_collection",
        lambda: None
    )

    result = rag_vector_store.search_similar_chunks(
        "What is React?"
    )

    assert len(result) == 1
    assert result[0]["content"] == "React is a JavaScript library."
    assert result[0]["source"] == "react_fundamentals.txt"
    assert result[0]["score"] == 0.95


def test_search_empty_query():
    result = rag_vector_store.search_similar_chunks("   ")
    assert result == []