"""Configuration settings for the application"""
import os
from pathlib import Path
from typing import Optional
from dotenv import load_dotenv

# Load environment variables from .env file
BASE_DIR = Path(__file__).parent.parent
load_dotenv(BASE_DIR / ".env")


def get_openai_api_key(api_key: Optional[str] = None) -> str:
    """
    Get OpenAI API key from parameter or environment variable
    
    Args:
        api_key: Optional API key from request. If provided, it takes precedence.
        
    Returns:
        str: OpenAI API key
        
    Raises:
        ValueError: If no API key is available
    """
    # Use provided API key if available
    if api_key and api_key.strip():
        return api_key.strip()
    
    # Fall back to environment variable
    env_key = os.getenv("OPENAI_API_KEY")
    if env_key and env_key.strip():
        return env_key.strip()
    
    # No API key available
    raise ValueError(
        "OpenAI API key is required. "
        "Please provide it in the request or set OPENAI_API_KEY in your .env file."
    )


# Application settings
CORS_ORIGINS = os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",")
MAX_FILE_SIZE = int(os.getenv("MAX_FILE_SIZE", str(10 * 1024 * 1024)))  # 10MB in bytes
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./resume_analyzer.db")

