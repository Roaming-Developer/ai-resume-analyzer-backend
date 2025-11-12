"""PDF parsing and text extraction service"""
import io
from typing import Optional
from fastapi import UploadFile, HTTPException
import PyPDF2


def extract_text_from_pdf(file: UploadFile) -> str:
    """
    Extract text content from a PDF file
    
    Args:
        file: UploadFile object containing the PDF
        
    Returns:
        str: Extracted text from the PDF
        
    Raises:
        HTTPException: If file is not a PDF or cannot be parsed
    """
    # Validate file type
    if not file.filename or not file.filename.lower().endswith('.pdf'):
        raise HTTPException(
            status_code=400,
            detail="File must be a PDF (.pdf extension)"
        )
    
    try:
        # Read file content
        contents = file.file.read()
        
        # Validate file size (10MB max)
        if len(contents) > 10 * 1024 * 1024:
            raise HTTPException(
                status_code=400,
                detail="File size exceeds 10MB limit"
            )
        
        # Reset file pointer for reading
        file.file.seek(0)
        
        # Parse PDF
        pdf_reader = PyPDF2.PdfReader(io.BytesIO(contents))
        
        # Extract text from all pages
        text_parts = []
        for page in pdf_reader.pages:
            text = page.extract_text()
            if text:
                text_parts.append(text)
        
        extracted_text = "\n".join(text_parts)
        
        if not extracted_text.strip():
            raise HTTPException(
                status_code=400,
                detail="Could not extract text from PDF. The file may be corrupted or contain only images."
            )
        
        return extracted_text
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=f"Error processing PDF: {str(e)}"
        )

