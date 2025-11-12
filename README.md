# AI Resume Analyzer Backend

FastAPI backend for analyzing resumes using OpenAI's GPT models. This API provides endpoints for resume analysis, comparison, and rewriting functionality.

## Features

- **Resume Analysis**: Analyze a resume PDF against a job description and get ATS score, matched/missing keywords, and suggestions
- **Resume Comparison**: Compare two resumes against the same job description
- **Resume Rewriting**: AI-powered rewriting of resume sections to better match job descriptions
- **Result Storage**: Store and retrieve analysis results using SQLite database
- **CORS Enabled**: Configured for frontend integration

## Requirements

- Python 3.8+
- OpenAI API key

## Installation

1. Clone the repository:

```bash
git clone <repository-url>
cd ai-resume-analyzer-backend
```

2. Create a virtual environment:

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. Create a `.env` file in the root directory:

```bash
cp .env.example .env
```

5. Edit `.env` and add your OpenAI API key:

```bash
OPENAI_API_KEY=your-openai-api-key-here
```

The `.env` file is gitignored and will not be committed to the repository.

## Running the Server

Start the FastAPI server using uvicorn:

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000`

API documentation (Swagger UI) will be available at:

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## API Endpoints

### 1. POST `/analyze`

Analyze a resume PDF against a job description.

**Request:** `multipart/form-data`

- `resume` (File): PDF file (max 10MB)
- `job_description` (string): Job description text

**Response:**

```json
{
  "result_id": "uuid-string",
  "score": 82,
  "matched_keywords": ["React", "Node.js"],
  "missing_keywords": ["Docker", "CI/CD"],
  "suggestions": "Include backend deployment..."
}
```

### 2. GET `/result/{result_id}`

Retrieve a previously stored analysis result.

**Response:** Same as `/analyze` response

### 3. POST `/compare`

Compare two resumes against the same job description.

**Request:** `multipart/form-data`

- `resume_1` (File): First PDF resume
- `resume_2` (File): Second PDF resume
- `job_description` (string): Job description text

**Response:**

```json
{
  "resume_1_score": 78,
  "resume_2_score": 85,
  "better_resume": "resume_2",
  "analysis_summary": "Resume 2 aligns better..."
}
```

### 4. POST `/rewrite`

Rewrite a resume section to better match a job description.

**Request:** `application/json`

```json
{
  "section_text": "Led team of developers...",
  "job_description": "Looking for a senior developer..."
}
```

**Response:**

```json
{
  "improved_text": "Led cross-functional teams...",
  "reasoning": "Reworded to highlight..."
}
```

### 5. GET `/health`

Health check endpoint.

**Response:**

```json
{
  "status": "ok"
}
```

## Project Structure

```
ai-resume-analyzer-backend/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI application entry point
│   ├── config.py            # Configuration settings
│   ├── database.py          # Database models and setup
│   ├── schemas.py           # Pydantic schemas
│   └── services/
│       ├── __init__.py
│       ├── openai_service.py  # OpenAI API integration
│       └── pdf_service.py     # PDF parsing utilities
├── internal_docs/
│   ├── BACKEND_PROMPT.md
│   ├── BACKEND_REQUIREMENTS.md
│   └── backend_types.py
├── requirements.txt
├── README.md
├── .env.example            # Environment variables template
├── .env                    # Environment variables (not in git)
└── .gitignore
```

## Configuration

Configuration is managed through environment variables in the `.env` file. See `.env.example` for all available options.

- **OPENAI_API_KEY**: Your OpenAI API key (required)
- **CORS_ORIGINS**: Comma-separated list of allowed origins (default: `http://localhost:3000`)
- **MAX_FILE_SIZE**: Maximum file upload size in bytes (default: `10485760` = 10MB)
- **DATABASE_URL**: Database connection string (default: `sqlite:///./resume_analyzer.db`)
- **OpenAI Model**: `gpt-4o-mini` (configurable in `app/services/openai_service.py`)

## Error Handling

All errors follow a consistent format:

```json
{
  "detail": "Error message"
}
```

Common HTTP status codes:

- `400`: Bad Request (invalid input, file validation errors)
- `404`: Not Found (result_id doesn't exist)
- `500`: Internal Server Error

## Development

### Running Tests

```bash
# Install test dependencies
pip install pytest pytest-asyncio httpx

# Run tests (when available)
pytest
```

### Code Style

The project follows PEP 8 style guidelines. Consider using:

- `black` for code formatting
- `flake8` for linting
- `mypy` for type checking

## Notes

- The API uses OpenAI's `gpt-4o-mini` model for cost efficiency
- Results are stored in SQLite database for persistence
- PDF files are validated for type and size before processing
- All responses are JSON formatted
- CORS is enabled for frontend integration

## License

[Add your license here]
