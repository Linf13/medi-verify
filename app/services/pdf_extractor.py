# ============================================================
# app/services/pdf_extractor.py
# ============================================================
# This file handles all PDF reading logic.
#
# Its one job is to take a PDF file, extract all the text
# from every page, and return it as a plain Python string.
#
# Why is this its own file?
# Keeping PDF logic separate means if we ever want to
# swap pdfplumber for another library, we only change
# this one file. Nothing else in the project needs to know
# how the text was extracted.
# ============================================================

import pdfplumber
import io
from typing import Tuple

def extract_text_from_pdf(file_bytes: bytes) -> Tuple[str, int]:
    """
    Takes a PDF as raw bytes and returns the extracted text
    and the number of pages that were read.

    Why bytes? Because when a file is uploaded through our
    API, FastAPI gives it to us as bytes — not a file path.
    We never save the PDF to disk. We read it in memory.

    Returns a tuple: (extracted_text, page_count)
    A tuple is just two values bundled together.
    """

    # io.BytesIO wraps raw bytes so pdfplumber can read them
    # as if they were a real file on disk
    pdf_file = io.BytesIO(file_bytes)

    # This will hold all the text we collect page by page
    all_text = []

    # Track how many pages we successfully read
    page_count = 0

    # Open the PDF using pdfplumber
    # 'with' means it automatically closes the file when done
    with pdfplumber.open(pdf_file) as pdf:

        # Loop through every page in the document
        for page in pdf.pages:

            # Extract the text from this single page
            # .extract_text() returns a string or None
            page_text = page.extract_text()

            # Only add the text if the page actually had content
            # Some pages are blank or only contain images
            if page_text:
                all_text.append(page_text)
                page_count += 1

    # If we found no text at all, the PDF might be scanned
    # (a scanned PDF is just images — no real text layer)
    if not all_text:
        raise ValueError(
            "No text could be extracted from this PDF. "
            "It may be a scanned document or image-only PDF."
        )

    # Join all pages together with a clear separator
    # so the LLM knows where one page ends and another begins
    full_text = "\n\n--- Page Break ---\n\n".join(all_text)

    return full_text, page_count