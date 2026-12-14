from fastapi import APIRouter, UploadFile, File, HTTPException, Form

from app.services.pdf_service import extract_text_from_pdf
from app.services.resume_ai_service import analyze_resume
from app.services.job_match_service import (
    analyze_job_match,
    calculate_job_match_score,
    calculate_required_skills_score
)
import traceback

router = APIRouter(
    prefix="/api/v1/resume",
    tags=["Resume Analyzer"]
)

MAX_FILE_SIZE = 5 * 1024 * 1024  # 5 MB


@router.post("/extract")
async def extract_resume_text(
    file: UploadFile = File(...)
):
    # Validate file extension
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed."
        )

    # Validate content type
    if file.content_type != "application/pdf":
        raise HTTPException(
            status_code=400,
            detail="Invalid file content type."
        )

    # Read maximum 5 MB + 1 byte
    pdf_bytes = await file.read(MAX_FILE_SIZE + 1)

    if len(pdf_bytes) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File size must not exceed 5 MB."
        )

    # Validate PDF signature
    if not pdf_bytes.startswith(b"%PDF-"):
        raise HTTPException(
            status_code=400,
            detail="Uploaded file is not a valid PDF."
        )

    try:
        extracted_text = extract_text_from_pdf(pdf_bytes)

        return {
            "success": True,
            "filename": file.filename,
            "extracted_text": extracted_text,
            "character_count": len(extracted_text)
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    finally:
        await file.close()


@router.post("/analyze")
async def analyze_resume_pdf(
    file: UploadFile = File(...)
):
    # Validate file extension
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed."
        )

    # Validate content type
    if file.content_type != "application/pdf":
        raise HTTPException(
            status_code=400,
            detail="Invalid file content type."
        )

    # Read maximum 5 MB + 1 byte
    pdf_bytes = await file.read(MAX_FILE_SIZE + 1)

    if len(pdf_bytes) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File size must not exceed 5 MB."
        )

    # Validate PDF signature
    if not pdf_bytes.startswith(b"%PDF-"):
        raise HTTPException(
            status_code=400,
            detail="Uploaded file is not a valid PDF."
        )

    try:
        # Step 1: Extract text from PDF
        resume_text = extract_text_from_pdf(pdf_bytes)

        # Step 2: Analyze extracted text using Gemini
        analysis = analyze_resume(resume_text)

        return {
            "success": True,
            "filename": file.filename,
            "analysis": analysis.model_dump()
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception as error:
        print("Resume analysis error:", str(error))
        raise HTTPException(
            status_code=502,
            detail="AI resume analysis failed. Please try again."
        )

    finally:
        await file.close()


@router.post("/match-job")
async def match_resume_with_job(
    file: UploadFile = File(...),
    job_description: str = Form(...)
):
    # Validate job description
    job_description = job_description.strip()

    if len(job_description) < 30:
        raise HTTPException(
            status_code=400,
            detail="Job description must contain at least 30 characters."
        )

    if len(job_description) > 20000:
        raise HTTPException(
            status_code=400,
            detail="Job description cannot exceed 20,000 characters."
        )

    # Validate PDF extension
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed."
        )

    if file.content_type != "application/pdf":
        raise HTTPException(
            status_code=400,
            detail="Invalid file content type."
        )

    try:
        # Read PDF
        pdf_bytes = await file.read(MAX_FILE_SIZE + 1)

        if len(pdf_bytes) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=413,
                detail="File size must not exceed 5 MB."
            )

        if not pdf_bytes.startswith(b"%PDF-"):
            raise HTTPException(
                status_code=400,
                detail="Uploaded file is not a valid PDF."
            )

        # Extract resume text
        resume_text = extract_text_from_pdf(pdf_bytes)

        # Analyze resume against job description
        analysis = analyze_job_match(
            resume_text,
            job_description
        )

        # Calculate score using Python
        match_score = calculate_job_match_score(analysis)
        required_skills_score = calculate_required_skills_score(analysis)

        return {
           "success": True,
           "filename": file.filename,
           "job_match_score": match_score,
           "required_skills_score": required_skills_score,
           "analysis": analysis.model_dump()
        }

    except HTTPException:
        raise

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception as error:
        print("Job matching error:", str(error))
        traceback.print_exc()
        raise HTTPException(
            status_code=502,
            detail="Job matching failed. Please try again."
        )

    finally:
        await file.close()
