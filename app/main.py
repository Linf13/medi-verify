# ============================================================
# app/main.py
# ============================================================
# This is the entry point of the application.
#
# It does three things:
#   1. Creates the FastAPI application instance
#   2. Registers our routes from routes.py
#   3. Provides a starting point for uvicorn to run the server
#
# When you start the server, this is the file that runs first.
# Everything else gets pulled in from here.
# ============================================================

from fastapi import FastAPI
from app.api.routes import router

# --- Create the FastAPI app ---
# This is the core application object.
# The title and description show up in the auto-generated
# API documentation at /docs
app = FastAPI(
    title="Medi-Verify",
    description="AI-powered medical document verification tool",
    version="1.0.0"
)

# --- Register our routes ---
# include_router() attaches all the endpoints we defined
# in routes.py to our main app.
# Without this line, none of our endpoints would exist.
app.include_router(router)