"""
Moteur RAG pour l'assistant
"""

import chromadb
from pathlib import Path
from typing import List, Dict, Any

from .config import CHROMA_DIR, DOCS_DIR, CHUNK_SIZE, CHUNK_OVERLAP


class RAGEngine:
    def __init__(self, collection_name: str = "abc_documents"):
        self.chroma_dir = CHROMA_DIR
        self.documents_dir = DOCS_DIR
        self.collection_name = collection_name
        
        self.chroma_dir.mkdir(parents=True, exist_ok=True)
        self.documents_dir.mkdir(parents=True, exist_ok=True)
        
        self.client = chromadb.PersistentClient(path=str(self.chroma_dir))
        self.collection = self._get_or_create_collection()
    
    def _get_or_create_collection(self):
        try:
            return self.client.get_collection(self.collection_name)
        except:
            return self.client.create_collection(name=self.collection_name)
    
    def search(self, query: str, top_k: int = 3) -> List[Dict[str, Any]]:
        try:
            results = self.collection.query(query_texts=[query], n_results=top_k)
            documents = []
            if results and results.get('documents') and results['documents'][0]:
                for i, doc in enumerate(results['documents'][0]):
                    source = results['metadatas'][0][i]['source']
                    documents.append({
                        "content": doc,
                        "source": source
                    })
            return documents
        except:
            return []
    
    def format_context(self, documents: List[Dict[str, Any]]) -> str:
        if not documents:
            return "Aucun document pertinent trouvé."
        return "\n---\n".join([f"📄 {d['source']}\n{d['content']}" for d in documents])
    
    def get_stats(self) -> Dict[str, Any]:
        return {
            "total_documents": self.collection.count(),
            "collection_name": self.collection_name
        }
    
    def add_document(self, content: str, source: str):
        chunks = self._chunk_text(content, CHUNK_SIZE)
        ids = [f"{source}_{i}" for i in range(len(chunks))]
        metadatas = [{"source": source, "chunk": i} for i in range(len(chunks))]
        self.collection.add(documents=chunks, metadatas=metadatas, ids=ids)
    
    def _chunk_text(self, text: str, chunk_size: int) -> List[str]:
        words = text.split()
        return [' '.join(words[i:i + chunk_size]) for i in range(0, len(words), chunk_size - CHUNK_OVERLAP)]
