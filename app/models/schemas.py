# ============================================================
# app/models/schemas.py
# ============================================================
# This file defines the structure of our data using Pydantic.
#
# Think of these as blueprints. They answer two questions:
#   1. What does a valid API response look like?
#   2. What shape is the data we pass between files?
#
# FastAPI uses these automatically to:
#   - Validate data (check it's the right type)
#   - Serialize responses (convert Python objects to JSON)
#   - Generate API documentation
# ============================================================

from pydantic import BaseModel
from typing import List

# --- Individual Flag ---
# Represents a single inconsistency or issue found in the document.
# For example: a medication dosage that seems too high.
class Flag(BaseModel):

    # A short title for the issue
    # Example: "Dosage Inconsistency"
    issue: str

    # A longer explanation of what was found
    # Example: "Prescribed dosage of 500mg exceeds typical adult range"
    detail: str

    # How serious is this issue?
    # We only allow three specific values: low, medium, high
    severity: str  # "low" | "medium" | "high"


# --- Full Verification Response ---
# This is what our /verify endpoint returns to the user.
# It contains a summary and a list of flags found in the document.
class VerificationResult(BaseModel):

    # A one or two sentence summary of the overall document
    # Example: "This appears to be a standard prescription for..."
    summary: str

    # A list of Flag objects — could be empty if no issues found
    # List[Flag] means "a list where every item is a Flag"
    flags: List[Flag]

    # An overall verdict on the document
    # We only allow three specific values
    verdict: str  # "consistent" | "needs_review" | "inconsistent"

    # How many pages were successfully extracted from the PDF
    pages_analyzed: int