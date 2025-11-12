"""Configuration settings for the application"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
BASE_DIR = Path(__file__).parent.parent
load_dotenv(BASE_DIR / ".env")


def get_openai_api_key() -> str:
    """Load OpenAI API key from environment variable"""
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise ValueError(
            "OPENAI_API_KEY environment variable is not set. "
            "Please create a .env file with OPENAI_API_KEY=your_key_here"
        )
    return api_key


# Application settings
CORS_ORIGINS = os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",")
MAX_FILE_SIZE = int(os.getenv("MAX_FILE_SIZE", str(10 * 1024 * 1024)))  # 10MB in bytes
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./resume_analyzer.db")

