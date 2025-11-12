"""Pydantic schemas for request/response validation"""
# Import types from backend_types.py
import sys
from pathlib import Path

# Add parent directory to path to import backend_types
backend_types_path = Path(__file__).parent.parent / "internal_docs"
sys.path.insert(0, str(backend_types_path.parent))
from internal_docs.backend_types import (
    AnalyzeResponse,
    ResultResponse,
    CompareResponse,
    RewriteRequest,
    RewriteResponse,
    HealthResponse,
)

# Re-export all schemas
__all__ = [
    "AnalyzeResponse",
    "ResultResponse",
    "CompareResponse",
    "RewriteRequest",
    "RewriteResponse",
    "HealthResponse",
]

