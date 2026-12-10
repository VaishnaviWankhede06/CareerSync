from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate

from app.core.config import settings
from app.schemas.resume import ResumeAnalysis


def get_resume_analyzer():

    if not settings.GEMINI_API_KEY:
        raise ValueError("Gemini API key is missing.")

    llm = ChatGoogleGenerativeAI(
        model=settings.GEMINI_MODEL,
        google_api_key=settings.GEMINI_API_KEY,
        temperature=0
    )

    structured_llm = llm.with_structured_output(ResumeAnalysis)

    prompt = ChatPromptTemplate.from_messages([
        (
            "system",
            """
            You are an expert technical resume analyzer.

            Analyze the provided resume carefully.

            Rules:
            1. Extract only information supported by the resume.
            2. Never invent candidate details, skills, experience,
               education, or projects.
            3. Use null when candidate name or experience is unavailable.
            4. Return empty lists when information is unavailable.
            5. Evaluate the resume using this scoring rubric:

               - Skills relevance: 0 to 25
               - Experience: 0 to 25
               - Projects: 0 to 25
               - Presentation: 0 to 25

            6. resume_score must equal the sum of all four
               score_breakdown categories.
            7. Give practical, specific improvements.
            8. Evaluate the resume content, not the candidate's
               personal characteristics.
            """
        ),
        (
            "human",
            "Analyze this resume:\n\n{resume_text}"
        )
    ])

    return prompt | structured_llm


def analyze_resume(resume_text: str) -> ResumeAnalysis:

    if not resume_text.strip():
        raise ValueError("Resume text cannot be empty.")

    analyzer = get_resume_analyzer()

    result = analyzer.invoke({
        "resume_text": resume_text
    })

    return result