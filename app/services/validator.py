# ============================================================
# app/services/validator.py
# ============================================================
# This file is the brain of the project.
#
# It takes extracted PDF text and sends it to OpenAI directly
# using the official openai library. No LangChain wrapper —
# just a clean, direct API call that's easy to understand
# and easy to explain in interviews.
#
# Pipeline:
#   extracted text → prompt → OpenAI API → parsed JSON
# ============================================================

from openai import OpenAI
from app.config import OPENAI_API_KEY
from app.models.schemas import VerificationResult, Flag
import json

def validate_document(extracted_text: str, pages_analyzed: int) -> VerificationResult:
    """
    Sends extracted PDF text to OpenAI for analysis.
    Returns a VerificationResult with flags and verdict.
    """

    # --- Set up the OpenAI client ---
    # We pass our API key directly from config.py
    client = OpenAI(api_key=OPENAI_API_KEY)

    # --- Build the prompt ---
    # The "system" message tells the AI what role to play.
    # The "user" message contains the actual document text.
    system_prompt = """You are a medical document verification assistant.
Your job is to analyze medical documents and identify inconsistencies,
missing information, or potential errors.

You must respond with ONLY valid JSON — no extra text, no explanations outside the JSON.

Your response must follow this exact structure:
{
    "summary": "A 1-2 sentence summary of what this document contains",
    "flags": [
        {
            "issue": "Short title of the issue",
            "detail": "Detailed explanation of the inconsistency or concern",
            "severity": "low" or "medium" or "high"
        }
    ],
    "verdict": "consistent" or "needs_review" or "inconsistent"
}

Verdict guidelines:
- "consistent": document looks complete and internally consistent
- "needs_review": minor issues or missing info worth checking
- "inconsistent": clear contradictions or serious concerns found

If no issues are found, return an empty list for flags and verdict of "consistent"."""

    user_prompt = f"""Please analyze the following medical document text and return your findings as JSON:

{extracted_text}"""

    # --- Call the OpenAI API ---
    # We use gpt-3.5-turbo — affordable and capable for this task.
    # temperature=0 means consistent, factual responses every time.
    response = client.chat.completions.create(
        model="gpt-3.5-turbo",
        temperature=0,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
    )

    # --- Extract the text from the response ---
    # The API returns an object — we pull out just the text content
    raw_response = response.choices[0].message.content

    # --- Parse the JSON response ---
    try:
        response_data = json.loads(raw_response)
    except json.JSONDecodeError:
        raise ValueError(
            "The AI returned an unexpected response format. Please try again."
        )

    # --- Build Flag objects ---
    flags = [
        Flag(
            issue=flag["issue"],
            detail=flag["detail"],
            severity=flag["severity"]
        )
        for flag in response_data.get("flags", [])
    ]

    # --- Return the final result ---
    return VerificationResult(
        summary=response_data.get("summary", "No summary provided."),
        flags=flags,
        verdict=response_data.get("verdict", "needs_review"),
        pages_analyzed=pages_analyzed
    )