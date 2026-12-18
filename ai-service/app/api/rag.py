
from typing import Literal

from fastapi import APIRouter, HTTPException, Header
from pydantic import BaseModel, Field
import logging

from app.services.rag_generation_service import generate_rag_answer


router = APIRouter(
    prefix="/api/v1/rag",
    tags=["RAG"]
)


class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(
        min_length=1,
        max_length=4000
    )


class RAGQuestionRequest(BaseModel):
    question: str = Field(
        min_length=3,
        max_length=2000
    )

    top_k: int = Field(
        default=5,
        ge=1,
        le=10
    )

    source: str | None = Field(
        default=None,
        description="Optional document filename for document-specific retrieval."
    )

    history: list[ChatMessage] = Field(
        default_factory=list,
        max_length=20,
        description="Previous conversation messages."
    )


@router.post("/ask")
def ask_rag_question(
    request: RAGQuestionRequest,
    user_id: str = Header(..., alias="X-User-ID")
):
    try:
        return generate_rag_answer(
            question=request.question,
            top_k=request.top_k,
            source=request.source,
            user_id=user_id,
            history=[
                message.model_dump()
                for message in request.history
            ]
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:
        logging.exception("RAG generation failed")
        raise HTTPException(
            status_code=500,
            detail="Failed to generate RAG answer."
        )
