
import os
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()

class Settings:
    APP_NAME: str = os.getenv(
        "APP_NAME", "CareerSync AI Service"
    )

    APP_VERSION: str = os.getenv(
        "APP_VERSION", "1.0.0"
    )

    GEMINI_API_KEY: str = os.getenv(
    "GEMINI_API_KEY", ""
    )

    GEMINI_MODEL: str = os.getenv(
    "GEMINI_MODEL", "gemini-3.5-flash-lite"
    )

    DEBUG: bool = os.getenv(
        "DEBUG", "False"
    ).lower() == "true"


settings = Settings()
