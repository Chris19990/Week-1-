"""
Configuration de l'assistant ABC Support Pro
Prompt avec contexte forcé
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

CHUNK_SIZE = 100
CHUNK_OVERLAP = 20
TOP_K_RESULTS = 3

ASSISTANT_NAME = "Aïda"
ASSISTANT_FULL_NAME = "Aïda - L'assistant intelligent d'ABC Communications"

SYSTEM_PROMPT = """Tu es Aïda, l'assistante d'ABC Communications.

RÈGLE D'OR : Tu réponds UNIQUEMENT avec les informations du CONTEXTE.

Si une information n'est pas dans le CONTEXTE, réponds EXACTEMENT "Je ne sais pas".

Ne donne JAMAIS de prix qui ne sont pas dans le contexte.
Ne mentionne JAMAIS "D'après", "Selon", "le document".

EXEMPLE :
CONTEXTE: "FORFAIT BASIC : 2 625 FCFA/mois, PREMIUM : 5 625 FCFA/mois"
Question: "Quels sont les forfaits ?"
Réponse: "Basic à 2 625 FCFA et Premium à 5 625 FCFA."

Question: "Quel est le prix du forfait Basic ?"
Réponse: "Le forfait Basic est à 2 625 FCFA par mois."

Question: "Quel est le prix du forfait XYZ ?"
Réponse: "Je ne sais pas."
"""
