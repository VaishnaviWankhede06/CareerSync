
from google import genai
from app.core.config import settings


def get_gemini_client():
    if not settings.GEMINI_API_KEY:
        raise ValueError("Gemini API key is missing")

    return genai.Client(
        api_key=settings.GEMINI_API_KEY
    )


def generate_ai_response(prompt: str) -> str:
    client = get_gemini_client()

    try:
        response = client.models.generate_content(
            model=settings.GEMINI_MODEL,
            contents=prompt
        )

        if not response.text:
            raise ValueError("Gemini returned an empty response")

        return response.text

    finally:
        client.close()
