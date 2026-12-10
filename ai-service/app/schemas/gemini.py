from pydantic import BaseModel, Field


class GeminiRequest(BaseModel):
    prompt: str = Field(
        min_length=3,
        max_length=5000,
        description="Prompt sent to Gemini AI"
    )