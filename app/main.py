"""FastAPI application main file"""
import uuid
import json
from fastapi import FastAPI, File, UploadFile, Form, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from typing import List

from app.config import CORS_ORIGINS
from app.database import get_db, init_db, AnalysisResult
from app.schemas import (
    AnalyzeResponse,
    ResultResponse,
    CompareResponse,
    RewriteRequest,
    RewriteResponse,
    HealthResponse,
)
from app.services.pdf_service import extract_text_from_pdf
from app.services.openai_service import (
    analyze_resume,
    compare_resumes,
    rewrite_section,
    check_openai_health,
)

# Initialize FastAPI app
app = FastAPI(
    title="AI Resume Analyzer API",
    description="Backend API for analyzing resumes using AI",
    version="0.1.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize database on startup
@app.on_event("startup")
async def startup_event():
    init_db()


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    return {"status": "ok"}


@app.post("/health/openai")
async def check_openai_api_health(api_key: str = Form(None)):
    """
    Check OpenAI API health and quota status
    
    - **api_key**: Optional OpenAI API key. If not provided, uses the key from .env file.
    
    Returns health status and error details if API is not accessible.
    """
    try:
        result = check_openai_health(api_key if api_key else None)
        status_code = 200 if result["status"] == "healthy" else 503
        return JSONResponse(status_code=status_code, content=result)
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={
                "status": "error",
                "message": f"Error checking OpenAI API: {str(e)}",
                "error_type": "check_error"
            }
        )


@app.post("/analyze", response_model=AnalyzeResponse)
async def analyze(
    resume: UploadFile = File(...),
    job_description: str = Form(...),
    api_key: str = Form(None),
    db: Session = Depends(get_db)
):
    """
    Analyze a resume PDF against a job description
    
    - **resume**: PDF file (max 10MB)
    - **job_description**: Job description text
    - **api_key**: Optional OpenAI API key. If not provided, uses the key from .env file.
    """
    try:
        # Validate inputs
        if not job_description.strip():
            raise HTTPException(status_code=400, detail="job_description cannot be empty")
        
        # Extract text from PDF
        resume_text = extract_text_from_pdf(resume)
        
        # Analyze using OpenAI
        analysis_result = analyze_resume(resume_text, job_description, api_key if api_key else None)
        
        # Generate unique result ID
        result_id = str(uuid.uuid4())
        
        # Store result in database
        db_result = AnalysisResult(
            result_id=result_id,
            score=analysis_result["score"],
            matched_keywords=json.dumps(analysis_result["matched_keywords"]),
            missing_keywords=json.dumps(analysis_result["missing_keywords"]),
            suggestions=analysis_result["suggestions"]
        )
        db.add(db_result)
        db.commit()
        
        return AnalyzeResponse(
            result_id=result_id,
            score=analysis_result["score"],
            matched_keywords=analysis_result["matched_keywords"],
            missing_keywords=analysis_result["missing_keywords"],
            suggestions=analysis_result["suggestions"]
        )
        
    except HTTPException:
        raise
    except ValueError as e:
        # Handle API key and quota errors
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/result/{result_id}", response_model=ResultResponse)
async def get_result(result_id: str, db: Session = Depends(get_db)):
    """
    Retrieve a previously stored analysis result by ID
    
    - **result_id**: Unique identifier from the analyze endpoint
    """
    db_result = db.query(AnalysisResult).filter(AnalysisResult.result_id == result_id).first()
    
    if not db_result:
        raise HTTPException(status_code=404, detail=f"Result with ID {result_id} not found")
    
    return ResultResponse(
        result_id=db_result.result_id,
        score=db_result.score,
        matched_keywords=json.loads(db_result.matched_keywords),
        missing_keywords=json.loads(db_result.missing_keywords),
        suggestions=db_result.suggestions
    )


@app.post("/compare", response_model=CompareResponse)
async def compare(
    resume_1: UploadFile = File(...),
    resume_2: UploadFile = File(...),
    job_description: str = Form(...),
    api_key: str = Form(None)
):
    """
    Compare two resumes against the same job description
    
    - **resume_1**: First PDF resume
    - **resume_2**: Second PDF resume
    - **job_description**: Job description text
    - **api_key**: Optional OpenAI API key. If not provided, uses the key from .env file.
    """
    try:
        # Validate inputs
        if not job_description.strip():
            raise HTTPException(status_code=400, detail="job_description cannot be empty")
        
        # Extract text from both PDFs
        resume_1_text = extract_text_from_pdf(resume_1)
        resume_2_text = extract_text_from_pdf(resume_2)
        
        # Compare using OpenAI
        comparison_result = compare_resumes(resume_1_text, resume_2_text, job_description, api_key if api_key else None)
        
        return CompareResponse(
            resume_1_score=comparison_result["resume_1_score"],
            resume_2_score=comparison_result["resume_2_score"],
            better_resume=comparison_result["better_resume"],
            analysis_summary=comparison_result["analysis_summary"]
        )
        
    except HTTPException:
        raise
    except ValueError as e:
        # Handle API key and quota errors
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/rewrite", response_model=RewriteResponse)
async def rewrite(request: RewriteRequest):
    """
    Rewrite a resume section to better match a job description
    
    - **section_text**: The text to rewrite
    - **job_description**: Job description for context
    - **api_key**: Optional OpenAI API key. If not provided, uses the key from .env file.
    """
    try:
        # Validate inputs
        if not request.section_text.strip():
            raise HTTPException(status_code=400, detail="section_text cannot be empty")
        if not request.job_description.strip():
            raise HTTPException(status_code=400, detail="job_description cannot be empty")
        
        # Rewrite using OpenAI
        rewrite_result = rewrite_section(
            request.section_text, 
            request.job_description, 
            request.api_key if request.api_key else None
        )
        
        return RewriteResponse(
            improved_text=rewrite_result["improved_text"],
            reasoning=rewrite_result["reasoning"]
        )
        
    except HTTPException:
        raise
    except ValueError as e:
        # Handle API key and quota errors
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# Global exception handler for consistent error format
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Handle all unhandled exceptions"""
    return JSONResponse(
        status_code=500,
        content={"detail": str(exc)}
    )

