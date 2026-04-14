# ============================================================
# app/config.py
# ============================================================
# This file loads our secret settings (like the API key)
# from the .env file and makes them available to the
# rest of the project.
#
# Why do this? So we never hardcode secrets directly
# into our code. If you share your code on GitHub,
# your API key stays private because .env is in .gitignore
# ============================================================

from dotenv import load_dotenv
import os

# This line reads the .env file and loads everything in it
# into the environment so Python can access it
load_dotenv()

# Read the API key from the environment
# os.getenv() looks for a variable by name
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# If no API key is found, raise an error immediately
# Better to fail here with a clear message than fail
# later with a confusing error deep in the code
if not OPENAI_API_KEY:
    raise ValueError("OPENAI_API_KEY not found. Make sure your .env file exists and contains the key.")