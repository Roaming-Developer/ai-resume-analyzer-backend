"""OpenAI API integration service"""
import json
from typing import List
from openai import OpenAI
from app.config import get_openai_api_key

# Initialize OpenAI client
client = OpenAI(api_key=get_openai_api_key())


def analyze_resume(resume_text: str, job_description: str) -> dict:
    """
    Analyze a resume against a job description using OpenAI
    
    Returns:
        dict with keys: score, matched_keywords, missing_keywords, suggestions
    """
    prompt = f"""You are an expert ATS (Applicant Tracking System) analyzer. Analyze the following resume against the job description and provide:

1. ATS compatibility score (0-100)
2. Matched keywords from the job description found in the resume
3. Missing important keywords from the job description
4. Actionable suggestions to improve the resume

Resume:
{resume_text}

Job Description:
{job_description}

Respond in JSON format with the following structure:
{{
    "score": <integer 0-100>,
    "matched_keywords": ["keyword1", "keyword2", ...],
    "missing_keywords": ["keyword1", "keyword2", ...],
    "suggestions": "<detailed suggestions as a string>"
}}
"""

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are an expert ATS analyzer. Always respond with valid JSON."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3,
            response_format={"type": "json_object"}
        )
        
        result = json.loads(response.choices[0].message.content)
        
        # Validate and ensure correct types
        return {
            "score": int(result.get("score", 0)),
            "matched_keywords": result.get("matched_keywords", []),
            "missing_keywords": result.get("missing_keywords", []),
            "suggestions": result.get("suggestions", "")
        }
        
    except json.JSONDecodeError as e:
        raise Exception(f"Failed to parse OpenAI response as JSON: {str(e)}")
    except Exception as e:
        raise Exception(f"OpenAI API error: {str(e)}")


def compare_resumes(resume_1_text: str, resume_2_text: str, job_description: str) -> dict:
    """
    Compare two resumes against a job description
    
    Returns:
        dict with keys: resume_1_score, resume_2_score, better_resume, analysis_summary
    """
    prompt = f"""You are an expert resume comparison analyst. Compare two resumes against the same job description and provide:

1. ATS score for Resume 1 (0-100)
2. ATS score for Resume 2 (0-100)
3. Which resume is better ("resume_1" or "resume_2")
4. A detailed analysis summary explaining the comparison

Resume 1:
{resume_1_text}

Resume 2:
{resume_2_text}

Job Description:
{job_description}

Respond in JSON format with the following structure:
{{
    "resume_1_score": <integer 0-100>,
    "resume_2_score": <integer 0-100>,
    "better_resume": "resume_1" or "resume_2",
    "analysis_summary": "<detailed comparison analysis as a string>"
}}
"""

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are an expert resume comparison analyst. Always respond with valid JSON."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3,
            response_format={"type": "json_object"}
        )
        
        result = json.loads(response.choices[0].message.content)
        
        # Validate and ensure correct types
        better_resume = result.get("better_resume", "resume_1")
        if better_resume not in ["resume_1", "resume_2"]:
            better_resume = "resume_1"
        
        return {
            "resume_1_score": int(result.get("resume_1_score", 0)),
            "resume_2_score": int(result.get("resume_2_score", 0)),
            "better_resume": better_resume,
            "analysis_summary": result.get("analysis_summary", "")
        }
        
    except json.JSONDecodeError as e:
        raise Exception(f"Failed to parse OpenAI response as JSON: {str(e)}")
    except Exception as e:
        raise Exception(f"OpenAI API error: {str(e)}")


def rewrite_section(section_text: str, job_description: str) -> dict:
    """
    Rewrite a resume section to better match a job description
    
    Returns:
        dict with keys: improved_text, reasoning
    """
    prompt = f"""You are an expert resume writer. Rewrite the following resume section to better align with the job description. Provide:

1. An improved version of the text
2. Reasoning explaining what changes were made and why

Resume Section:
{section_text}

Job Description:
{job_description}

Respond in JSON format with the following structure:
{{
    "improved_text": "<the rewritten/improved text>",
    "reasoning": "<explanation of changes made>"
}}
"""

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are an expert resume writer. Always respond with valid JSON."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.5,
            response_format={"type": "json_object"}
        )
        
        result = json.loads(response.choices[0].message.content)
        
        return {
            "improved_text": result.get("improved_text", section_text),
            "reasoning": result.get("reasoning", "")
        }
        
    except json.JSONDecodeError as e:
        raise Exception(f"Failed to parse OpenAI response as JSON: {str(e)}")
    except Exception as e:
        raise Exception(f"OpenAI API error: {str(e)}")

