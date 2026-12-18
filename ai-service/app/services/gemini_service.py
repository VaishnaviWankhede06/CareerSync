
# from google import genai
# from app.core.config import settings


# def get_gemini_client():
#     if not settings.GEMINI_API_KEY:
#         raise ValueError("Gemini API key is missing")

#     return genai.Client(
#         api_key=settings.GEMINI_API_KEY
#     )


# def generate_ai_response(prompt: str) -> str:
#     client = get_gemini_client()

#     try:
#         response = client.models.generate_content(
#             model=settings.GEMINI_MODEL,
#             contents=prompt
#         )

#         if not response.text:
#             raise ValueError("Gemini returned an empty response")

#         return response.text

#     finally:
#         client.close()



import time

from google import genai
from google.genai.errors import APIError

from app.core.config import settings


def get_gemini_client():
    if not settings.GEMINI_API_KEY:
        raise ValueError("Gemini API key is missing")

    return genai.Client(
        api_key=settings.GEMINI_API_KEY
    )


def generate_ai_response(prompt: str) -> str:
    client = get_gemini_client()

    max_attempts = 3
    retryable_status_codes = {429, 500, 502, 503, 504}

    try:
        for attempt in range(max_attempts):
            try:
                response = client.models.generate_content(
                    model=settings.GEMINI_MODEL,
                    contents=prompt
                )

                if not response.text:
                    raise ValueError(
                        "Gemini returned an empty response"
                    )

                return response.text

            except APIError as error:
                status_code = getattr(
                    error, "code", None
                )

                if (
                    status_code not in retryable_status_codes
                    or attempt == max_attempts - 1
                ):
                    raise

                wait_time = 2 ** (attempt + 1)

                print(
                    f"Gemini API error {status_code}. "
                    f"Retrying in {wait_time} seconds..."
                )

                time.sleep(wait_time)

    finally:
        client.close()
