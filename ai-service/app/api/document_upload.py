


from fastapi import APIRouter, UploadFile, File, HTTPException, Form, Header
from pathlib import Path
import re

from app.services.rag_ingestion_pipeline import run_rag_ingestion

router = APIRouter(
    prefix="/api/v1/rag",
    tags=["RAG Documents"]
)

DOCUMENTS_PATH = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "rag_documents"
)

ALLOWED_EXTENSIONS = {".pdf", ".txt"}
MAX_FILE_SIZE = 5 * 1024 * 1024


@router.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    user_id: str = Form(...)
):
    if not re.fullmatch(r"[a-zA-Z0-9_-]{1,128}", user_id):
        raise HTTPException(status_code=400, detail="Invalid user ID.")

    file_extension = Path(file.filename or "").suffix.lower()

    if file_extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Only PDF and TXT files are allowed."
        )

    content = await file.read()

    if not content:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")

    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400,
            detail="File size must not exceed 5 MB."
        )

    safe_filename = Path(file.filename or "").name

    user_documents_path = DOCUMENTS_PATH / user_id
    user_documents_path.mkdir(parents=True, exist_ok=True)

    file_path = user_documents_path / safe_filename

    if file_path.exists():
        raise HTTPException(
            status_code=409,
            detail="You have already uploaded a document with this filename."
        )

    try:
        file_path.write_bytes(content)

        result = run_rag_ingestion(file_path, user_id)

        return {
            "message": "Document uploaded and indexed successfully.",
            "filename": safe_filename,
            "ingestion": result
        }

    except Exception:
        if file_path.exists():
            file_path.unlink()

        raise HTTPException(
            status_code=500,
            detail="Document ingestion failed."
        )

    finally:
        await file.close()

@router.get("/documents")
def get_user_documents(
    user_id: str = Header(..., alias="X-User-ID")
):
    if not re.fullmatch(r"[a-zA-Z0-9_-]{1,128}", user_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid user ID."
        )

    user_documents_path = DOCUMENTS_PATH / user_id

    if not user_documents_path.exists():
        return {
            "success": True,
            "documents": []
        }

    documents = [
        {
            "filename": file.name,
            "file_type": file.suffix.lower().replace(".", "")
        }
        for file in user_documents_path.iterdir()
        if file.is_file() and file.suffix.lower() in ALLOWED_EXTENSIONS
    ]

    documents.sort(key=lambda document: document["filename"].lower())

    return {
        "success": True,
        "total_documents": len(documents),
        "documents": documents
    }