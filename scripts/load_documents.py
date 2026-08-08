#!/usr/bin/env python3
"""
Chargement des documents dans la base RAG
"""

import sys
from pathlib import Path

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from app.src.rag import RAGEngine


def main():
    print("=" * 60)
    print("📚 CHARGEMENT DES DOCUMENTS")
    print("=" * 60)
    
    rag = RAGEngine()
    
    # Supprimer l'ancienne collection
    try:
        rag.client.delete_collection(rag.collection_name)
        print("🗑️ Ancienne collection supprimée")
    except:
        pass
    
    # Recréer
    rag.collection = rag._get_or_create_collection()
    
    docs_dir = Path("app/documents")
    total_chunks = 0
    
    for file_path in docs_dir.glob("*.txt"):
        print(f"\n📄 {file_path.name}")
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Découper en sections
        sections = content.split('============================================================')
        count = 0
        for i, section in enumerate(sections):
            section = section.strip()
            if section and len(section) > 20:
                rag.add_document(section, f"{file_path.stem}_{i}")
                count += 1
                print(f"   ✅ Section {i+1} ajoutée")
        
        print(f"   ✅ {count} sections importées")
        total_chunks += count
    
    print("\n" + "=" * 60)
    stats = rag.get_stats()
    print(f"✅ Total : {stats['total_documents']} chunks")
    print("=" * 60)


if __name__ == "__main__":
    main()
