import os
from pathlib import Path

# Main project directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Project folders
INPUT_DIR = BASE_DIR / "input"
JOB_DESCRIPTION_DIR = INPUT_DIR / "job_description"
RESUME_DIR = INPUT_DIR / "resumes"

OUTPUT_DIR = BASE_DIR / "output"
REPORT_DIR = OUTPUT_DIR / "reports"
PROFILE_DIR = OUTPUT_DIR / "candidate_profiles"

# Gemini configuration
DEFAULT_GEMINI_MODEL = "gemini/gemini-3.5-flash-lite"


def get_gemini_api_key() -> str | None:
    """Resolve GEMINI_API_KEY from environment variables or Streamlit secrets."""
    api_key = os.getenv("GEMINI_API_KEY")
    if api_key and api_key.strip():
        return api_key.strip()

    try:
        import streamlit as st

        if "GEMINI_API_KEY" in st.secrets:
            secret_val = str(st.secrets["GEMINI_API_KEY"]).strip()
            if secret_val:
                os.environ["GEMINI_API_KEY"] = secret_val
                return secret_val
    except Exception:
        pass

    return None


def get_gemini_model() -> str:
    """Resolve Gemini model name from environment, Streamlit secrets, or default."""
    model = os.getenv("GEMINI_MODEL")
    if model and model.strip():
        return model.strip()

    try:
        import streamlit as st

        if "GEMINI_MODEL" in st.secrets:
            secret_model = str(st.secrets["GEMINI_MODEL"]).strip()
            if secret_model:
                return secret_model
    except Exception:
        pass

    return DEFAULT_GEMINI_MODEL


GEMINI_MODEL = get_gemini_model()
GEMINI_API_KEY = get_gemini_api_key()
