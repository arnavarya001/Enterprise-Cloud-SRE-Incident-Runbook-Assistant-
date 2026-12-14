"""Central configuration. Secrets come from .env, never hardcoded."""
import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

PDF_PATH = BASE_DIR / "data" / "titancloud_sre_incident_runbook_50p.pdf"
DB_DIR = str(BASE_DIR / "chroma_db")
OUTPUT_DIR = BASE_DIR / "outputs"
COLLECTION_NAME = "titancloud_runbook"

CHUNK_SIZE = 1200      # characters
CHUNK_OVERLAP = 200    # characters
TOP_K = 5

LLM_MODEL = "claude-sonnet-4-6"
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
