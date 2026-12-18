
import pytest

from app.services import rag_generation_service


def test_generate_rag_answer(monkeypatch):
    def mock_search(question, limit):
        return [
            {
                "content": "React components are reusable UI building blocks.",
                "source": "react_fundamentals.txt",
                "chunk_index": 0,
                "score": 0.85
            }
        ]

    def mock_generate(prompt):
        assert "React components" in prompt
        assert "reusable UI building blocks" in prompt
        return "React components are reusable UI building blocks."

    monkeypatch.setattr(
        rag_generation_service,
        "search_similar_chunks",
        mock_search
    )

    monkeypatch.setattr(
        rag_generation_service,
        "generate_ai_response",
        mock_generate
    )

    result = rag_generation_service.generate_rag_answer(
        "What are React components?"
    )

    assert result["answer"] == (
        "React components are reusable UI building blocks."
    )
    assert result["sources"] == ["react_fundamentals.txt"]
    assert len(result["retrieved_chunks"]) == 1


def test_generate_rag_answer_without_context(monkeypatch):
    monkeypatch.setattr(
        rag_generation_service,
        "search_similar_chunks",
        lambda question, limit: []
    )

    result = rag_generation_service.generate_rag_answer(
        "What is Python?"
    )

    assert result["sources"] == []
    assert result["retrieved_chunks"] == []
    assert "couldn't find relevant information" in result["answer"]


def test_generate_rag_answer_empty_question():
    with pytest.raises(ValueError):
        rag_generation_service.generate_rag_answer("")


def test_generate_rag_answer_specific_document(monkeypatch):
    def mock_get_document_chunks(source):
        assert source == "company.pdf"

        return [
            {
                "content": "ASAP means As Soon As Possible.",
                "source": "company.pdf",
                "chunk_index": 0
            },
            {
                "content": "FYI means For Your Information.",
                "source": "company.pdf",
                "chunk_index": 1
            }
        ]

    def mock_generate(prompt):
        assert "ASAP means" in prompt
        assert "FYI means" in prompt
        return "ASAP and FYI are company short forms."

    monkeypatch.setattr(
        rag_generation_service,
        "get_document_chunks",
        mock_get_document_chunks
    )

    monkeypatch.setattr(
        rag_generation_service,
        "generate_ai_response",
        mock_generate
    )

    result = rag_generation_service.generate_rag_answer(
        question="Explain company short forms.",
        source="company.pdf"
    )

    assert result["answer"] == (
        "ASAP and FYI are company short forms."
    )
    assert result["sources"] == ["company.pdf"]
    assert len(result["retrieved_chunks"]) == 2
    assert result["retrieved_chunks"][0]["chunk_index"] == 0
    assert result["retrieved_chunks"][1]["chunk_index"] == 1


def test_generate_rag_answer_unknown_document(monkeypatch):
    monkeypatch.setattr(
        rag_generation_service,
        "get_document_chunks",
        lambda source: []
    )

    result = rag_generation_service.generate_rag_answer(
        question="Explain this document.",
        source="unknown.pdf"
    )

    assert result["sources"] == []
    assert result["retrieved_chunks"] == []
    assert "couldn't find relevant information" in result["answer"]
