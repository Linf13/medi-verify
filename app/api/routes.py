# ============================================================
# app/api/routes.py
# ============================================================
# This file defines all the API endpoints for our project.
#
# An endpoint is a URL that accepts requests and returns
# responses. Think of it as a door into our application.
#
# We have three endpoints:
#   GET  /          → health check (is the server running?)
#   GET  /health    → detailed status info
#   POST /verify    → the main endpoint: upload PDF, get results
#
# Why is this its own file?
# Keeping routes separate from main.py is cleaner and makes
# it easy to add more route files later as the project grows.
# ============================================================

from fastapi import APIRouter, UploadFile, File, HTTPException
from app.services.pdf_extractor import extract_text_from_pdf
from app.services.validator import validate_document
from app.models.schemas import VerificationResult

# APIRouter is like a mini FastAPI app.
# We define routes here and register them in main.py.
# The prefix "/api" means all routes here start with /api
router = APIRouter()


# --- Endpoint 1: Root health check ---
# GET / → just confirms the server is alive
# This is the first thing you check when something isn't working
@router.get("/")
def root():
    return {"status": "running", "message": "Welcome to Medi-Verify API"}


# --- Endpoint 2: Detailed health check ---
# GET /health → returns version and status info
@router.get("/health")
def health_check():
    return {
        "status": "healthy",
        "version": "1.0.0",
        "description": "AI-powered medical document verification tool"
    }


# --- Endpoint 3: The main verification endpoint ---
# POST /verify → accepts a PDF, returns verification results
#
# UploadFile is FastAPI's built-in type for handling file uploads.
# File(...) means this field is required — the request will fail
# if no file is provided.
#
# response_model=VerificationResult tells FastAPI to validate
# and format our response using the VerificationResult schema.
@router.post("/verify", response_model=VerificationResult)
async def verify_document(file: UploadFile = File(...)):

    # --- Validation: check the file is a PDF ---
    # We check the content type to make sure the user
    # actually uploaded a PDF and not some other file type
    if file.content_type != "application/pdf":
        raise HTTPException(
            status_code=400,
            detail="Invalid file type. Please upload a PDF file."
        )

    # --- Read the file contents ---
    # .read() loads the entire file into memory as bytes
    # We use await because this is an async operation —
    # it doesn't block the server while reading
    file_bytes = await file.read()

    # --- Check the file isn't empty ---
    if not file_bytes:
        raise HTTPException(
            status_code=400,
            detail="The uploaded file is empty."
        )

    # --- Step 1: Extract text from the PDF ---
    # We wrap this in try/except to handle errors gracefully.
    # If extraction fails, we return a clear error message
    # instead of crashing the server.
    try:
        extracted_text, pages_analyzed = extract_text_from_pdf(file_bytes)
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to extract text from PDF: {str(e)}"
        )

    # --- Step 2: Run the validation pipeline ---
    try:
        result = validate_document(extracted_text, pages_analyzed)
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Validation failed: {str(e)}"
        )

    # --- Step 3: Return the result ---
    # FastAPI automatically converts this Pydantic object to JSON
    return result