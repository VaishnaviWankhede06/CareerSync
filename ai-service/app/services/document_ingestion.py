
from pathlib import Path
import pymupdf

DOCUMENTS_PATH = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "rag_documents"
)

CHUNK_SIZE = 150
CHUNK_OVERLAP = 30


def load_text_documents():
    """
    Load all text documents from the RAG documents folder.
    """

    documents = []

    for file_path in DOCUMENTS_PATH.glob("*.txt"):
        content = file_path.read_text(
            encoding="utf-8"
        ).strip()

        if content:
            documents.append({
                "content": content,
                "source": file_path.name
            })

    return documents

def load_pdf_documents():
    documents = []

    for file_path in DOCUMENTS_PATH.glob("*.pdf"):
        try:
            with pymupdf.open(file_path) as pdf:
                pages_text = [
                    page.get_text("text")
                    for page in pdf
                ]

            content = "\n".join(pages_text).strip()

            if content:
                documents.append({
                    "content": content,
                    "source": file_path.name
                })

        except Exception as error:
            print(f"Failed to read PDF {file_path.name}: {error}")

    return documents

def split_text_into_chunks(
    text: str,
    chunk_size: int = CHUNK_SIZE,
    chunk_overlap: int = CHUNK_OVERLAP
):
    """
    Split text into smaller overlapping chunks.
    """

    if chunk_size <= 0:
        raise ValueError("Chunk size must be positive.")

    if chunk_overlap < 0 or chunk_overlap >= chunk_size:
        raise ValueError(
            "Chunk overlap must be smaller than chunk size."
        )

    words = text.split()

    chunks = []
    start = 0

    while start < len(words):
        end = start + chunk_size

        chunk = " ".join(words[start:end])

        chunks.append(chunk)

        start += chunk_size - chunk_overlap

    return chunks


def ingest_documents():
    """
    Load documents and convert them into chunks.
    """

    documents = load_text_documents() + load_pdf_documents()

    all_chunks = []

    for document in documents:
        chunks = split_text_into_chunks(
            document["content"]
        )

        for index, chunk in enumerate(chunks):
            all_chunks.append({
                "content": chunk,
                "source": document["source"],
                "chunk_index": index
            })

    return all_chunks




def ingest_single_document(file_path: Path, user_id: str):
    """
    Ingest only one uploaded document for a specific user.
    """

    file_path = Path(file_path)

    if not file_path.exists():
        raise FileNotFoundError("Document not found.")

    extension = file_path.suffix.lower()

    if extension == ".txt":
        content = file_path.read_text(
            encoding="utf-8"
        ).strip()

    elif extension == ".pdf":
        with pymupdf.open(file_path) as pdf:
            content = "\n".join(
                page.get_text("text") for page in pdf
            ).strip()

    else:
        raise ValueError("Only PDF and TXT files are supported.")

    if not content:
        raise ValueError("Document contains no readable text.")

    chunks = split_text_into_chunks(content)

    return [
        {
            "content": chunk,
            "source": file_path.name,
            "chunk_index": index,
            "user_id": user_id
        }
        for index, chunk in enumerate(chunks)
    ]
