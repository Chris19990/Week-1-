"""
Configuration de l'assistant ABC Support Pro
"""

import os
from pathlib import Path

BASE_DIR = Path(__file__).parent.parent.parent
APP_DIR = BASE_DIR / "app"
DOCS_DIR = APP_DIR / "documents"
DATA_DIR = APP_DIR / "data"
CHROMA_DIR = DATA_DIR / "chroma_db"

DOCS_DIR.mkdir(parents=True, exist_ok=True)
DATA_DIR.mkdir(parents=True, exist_ok=True)
CHROMA_DIR.mkdir(parents=True, exist_ok=True)

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
OLLAMA_API_URL = f"{OLLAMA_URL}/api"

MODEL_CHAT = "llama3.2:3b"
MODEL_EMBED = "nomic-embed-text"

CHUNK_SIZE = 150
CHUNK_OVERLAP = 30
TOP_K_RESULTS = 3

ASSISTANT_NAME = "Aïda"
ASSISTANT_FULL_NAME = "Aïda - L'assistant intelligent d'ABC Communications"

SYSTEM_PROMPT = """Tu es Aïda, l'assistante d'ABC Communications.

Tu dois répondre UNIQUEMENT avec les informations du CONTEXTE fourni.

Si une information n'est pas dans le CONTEXTE, réponds "Je ne sais pas".

Ne donne JAMAIS d'informations personnelles.

Sois courte et précise.
"""
