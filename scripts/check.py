#!/usr/bin/env python3
"""
Vérification du système
"""

import sys
from pathlib import Path

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from app.src.rag import RAGEngine
from app.src.config import MODEL_CHAT


def main():
    print("=" * 60)
    print("🔍 VÉRIFICATION DU SYSTÈME")
    print("=" * 60)
    
    print("\n📚 Base RAG:")
    rag = RAGEngine()
    stats = rag.get_stats()
    print(f"   - Collection: {stats['collection_name']}")
    print(f"   - Chunks: {stats['total_documents']}")
    
    print("\n🔎 Test de recherche:")
    queries = ["forfait basic", "payer facture", "service client"]
    for q in queries:
        results = rag.search(q, top_k=2)
        print(f"   - '{q}': {len(results)} résultats")
    
    print(f"\n🤖 Modèle: {MODEL_CHAT}")
    print("\n✅ Système prêt !")
    print("=" * 60)


if __name__ == "__main__":
    main()
