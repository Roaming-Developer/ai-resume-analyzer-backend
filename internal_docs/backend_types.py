"""
Type definitions for Backend API - AI Resume Analyzer
These types match the frontend TypeScript interfaces exactly.
"""

from pydantic import BaseModel
from typing import List, Literal, Optional


class AnalyzeResponse(BaseModel):
    """Response from POST /analyze"""
    result_id: str
    score: int  # 0-100
    matched_keywords: List[str]
    missing_keywords: List[str]
    suggestions: str


class ResultResponse(BaseModel):
    """Response from GET /result/{result_id}"""
    result_id: str
    score: int  # 0-100
    matched_keywords: List[str]
    missing_keywords: List[str]
    suggestions: str


class CompareResponse(BaseModel):
    """Response from POST /compare"""
    resume_1_score: int  # 0-100
    resume_2_score: int  # 0-100
    better_resume: Literal["resume_1", "resume_2"]
    analysis_summary: str


class RewriteRequest(BaseModel):
    """Request body for POST /rewrite"""
    section_text: str
    job_description: str
    api_key: Optional[str] = None


class RewriteResponse(BaseModel):
    """Response from POST /rewrite"""
    improved_text: str
    reasoning: str


class HealthResponse(BaseModel):
    """Response from GET /health"""
    status: str


class ApiError(BaseModel):
    """Error response format"""
    detail: Optional[str] = None
    message: Optional[str] = None

