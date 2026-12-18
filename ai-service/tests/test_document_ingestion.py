
from app.services.document_ingestion import (
    load_text_documents,
    split_text_into_chunks,
    ingest_documents
)


def test_load_text_documents():
    documents = load_text_documents()

    assert len(documents) > 0
    assert documents[0]["source"].endswith(".txt")


def test_split_text_into_chunks():
    text = " ".join(["React"] * 1200)

    chunks = split_text_into_chunks(
        text,
        chunk_size=500,
        chunk_overlap=100
    )

    assert len(chunks) == 3


def test_ingest_documents():
    chunks = ingest_documents()

    assert len(chunks) > 0
    assert "content" in chunks[0]
    assert "source" in chunks[0]
    assert "chunk_index" in chunks[0]

def test_load_pdf_documents(tmp_path, monkeypatch):
    import pymupdf
    import app.services.document_ingestion as ingestion

    pdf_path = tmp_path / "nodejs_fundamentals_rag_sample.pdf"

    pdf = pymupdf.open()
    page = pdf.new_page()
    page.insert_text(
        (50, 50),
        "Node.js is a JavaScript runtime environment."
    )
    pdf.save(pdf_path)
    pdf.close()

    monkeypatch.setattr(ingestion, "DOCUMENTS_PATH", tmp_path)

    documents = ingestion.load_pdf_documents()

    assert len(documents) == 1
    assert documents[0]["source"] == "nodejs_fundamentals_rag_sample.pdf"
    assert "Node.js" in documents[0]["content"]