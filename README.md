# Medi-Verify

An AI-powered medical document verification tool built with Python and FastAPI.

Users upload a PDF document, the backend extracts the text, sends it through
an OpenAI-based validation pipeline, and returns structured JSON flagging
any inconsistencies found in the document.

---

## Tech Stack

- **Python 3.11**
- **FastAPI** — REST API framework
- **OpenAI API** — LLM-based document analysis
- **pdfplumber** — PDF text extraction
- **Pydantic** — response validation and serialization
- **Uvicorn** — ASGI server

---

## Project Structure
medi-verify/
├── app/
│   ├── main.py              # FastAPI app entry point
│   ├── config.py            # Environment variable loading
│   ├── api/
│   │   └── routes.py        # API endpoint definitions
│   ├── models/
│   │   └── schemas.py       # Pydantic request/response models
│   └── services/
│       ├── pdf_extractor.py # PDF text extraction logic
│       └── validator.py     # OpenAI validation pipeline
├── tests/
│   └── sample.pdf           # Sample test document
├── .env                     # API key (never committed)
├── .gitignore
└── requirements.txt

---

## API Endpoints

| Method | Endpoint  | Description                        |
|--------|-----------|------------------------------------|
| GET    | /         | Health check                       |
| GET    | /health   | Returns version and status info    |
| POST   | /verify   | Upload a PDF and get verification  |

---

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/yourusername/medi-verify.git
cd medi-verify
```

### 2. Create and activate a virtual environment

```bash
python3 -m venv venv

# Mac/Linux
source venv/bin/activate

# Windows
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Set up your environment variables

Create a `.env` file in the root directory:
OPENAI_API_KEY=your-api-key-here

Get your API key at: https://platform.openai.com/api-keys

### 5. Run the server

```bash
uvicorn app.main:app --reload
```

The API will be available at `http://127.0.0.1:8000`

Interactive documentation: `http://127.0.0.1:8000/docs`

---

## Sample Input / Output

**Input:** A PDF containing the following text:
Patient: John Doe
Date: 2024-01-15
Diagnosis: Hypertension
Medication: Lisinopril 10mg
Dosage: Take 500mg twice daily
Doctor: Dr. Smith
Doctor Signature: Dr. Johnson

**Output:**

```json
{
  "summary": "This document contains information about a patient named John Doe diagnosed with hypertension and prescribed Lisinopril 10mg.",
  "flags": [
    {
      "issue": "Inconsistent Dosage Information",
      "detail": "The dosage states 'Take 500mg twice daily', which is inconsistent with the medication Lisinopril 10mg.",
      "severity": "medium"
    },
    {
      "issue": "Doctor Signature Mismatch",
      "detail": "The doctor is listed as Dr. Smith but the signature mentions Dr. Johnson.",
      "severity": "low"
    }
  ],
  "verdict": "needs_review",
  "pages_analyzed": 1
}
```

---

## How It Works

1. A PDF is uploaded to the `POST /verify` endpoint
2. `pdf_extractor.py` reads the file bytes and extracts all text using pdfplumber
3. The extracted text is passed to `validator.py`
4. `validator.py` sends the text to OpenAI's `gpt-3.5-turbo` model with a structured prompt
5. The model returns a JSON analysis identifying inconsistencies
6. The response is validated against the `VerificationResult` Pydantic schema
7. Clean, structured JSON is returned to the user

---

## Error Handling

- Non-PDF uploads return a `400` error with a clear message
- Empty files return a `400` error
- Scanned or image-only PDFs return a `422` error explaining no text was found
- OpenAI failures return a `500` error with details

---

## Interview Explanation

> "Medi-Verify is a REST API I built with FastAPI and Python. It accepts PDF uploads,
> extracts the text using pdfplumber, and sends it to OpenAI's GPT-3.5 model with a
> structured prompt that instructs the model to act as a medical document reviewer.
> The model returns JSON flagging any inconsistencies — like mismatched dosages or
> conflicting doctor names. I used Pydantic to enforce the response shape and handled
> errors at each layer so the API fails gracefully. The project taught me how to build
> a layered backend architecture, work with external APIs, and structure a Python
> project professionally."

---

## Limitations

- Does not support scanned PDFs (image-based documents have no text layer)
- Not a substitute for professional medical review
- Analysis quality depends on the clarity of the document text

---

## License

MIT