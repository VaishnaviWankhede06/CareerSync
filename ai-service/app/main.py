
from fastapi import FastAPI
from app.core.config import settings
from fastapi import HTTPException
from google.genai import errors
from app.schemas.gemini import GeminiRequest
from app.services.gemini_service import generate_ai_response
from app.api.resume import router as resume_router
from fastapi.middleware.cors import CORSMiddleware
from app.api.roadmap import router as roadmap_router
from app.api import rag
from app.api import document_upload

app = FastAPI(
    title=settings.APP_NAME,
    description="GenAI-powered features for CareerSync",
    version=settings.APP_VERSION,
    debug=settings.DEBUG
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "https://career-sync-gamma-seven.vercel.app"
    ],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

app.include_router(resume_router)
app.include_router(roadmap_router)
app.include_router(rag.router)
app.include_router(document_upload.router)
@app.get("/")
def home():
    return {
        "message": "Welcome to CareerSync AI Service!",
        "status": "Running",
        "application": settings.APP_NAME,
        "version": settings.APP_VERSION
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": settings.APP_NAME
    }


@app.post("/api/v1/gemini/generate")
def generate_gemini_response(request: GeminiRequest):
    try:
        answer = generate_ai_response(request.prompt)

        return {
            "success": True,
            "prompt": request.prompt,
            "response": answer
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except errors.APIError as error:
        print("\n--- GEMINI API ERROR ---")
        print(f"Error Code: {error.code}")
        print(f"Error Message: {error.message}")
        print("------------------------\n")

        raise HTTPException(
            status_code=502,
            detail="Gemini API request failed. Check terminal for details."
        )

    except Exception as error:
        print("Unexpected error:", str(error))

        raise HTTPException(
            status_code=500,
            detail="An unexpected error occurred."
        )