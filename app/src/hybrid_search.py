"""
Recherche hybride : Vectorielle + Full-text (BM25)
Avec reranking léger
"""

import math
from collections import defaultdict
from typing import List, Dict, Any, Tuple
from pathlib import Path

from rank_bm25 import BM25Okapi

from .config import TOP_K_VECTOR, TOP_K_FINAL, BM25_WEIGHT, VECTOR_WEIGHT


class HybridSearch:
    """
    Combine recherche vectorielle (ChromaDB) et full-text (BM25)
    """
    
    def __init__(self, rag_engine):
        self.rag = rag_engine
        self.bm25_index = None
        self.documents = []
        self.is_initialized = False
    
    def initialize_bm25(self):
        """Initialise l'index BM25 à partir des documents Chroma"""
        try:
            # Récupérer tous les documents
            all_docs = self.rag.collection.get()
            
            if not all_docs or not all_docs.get('documents'):
                self.is_initialized = True
                return
            
            # Préparer les documents pour BM25
            self.documents = all_docs['documents']
            tokenized_docs = [doc.split() for doc in self.documents]
            self.bm25_index = BM25Okapi(tokenized_docs)
            self.is_initialized = True
            print(f"   ✅ BM25 initialisé avec {len(self.documents)} documents")
            
        except Exception as e:
            print(f"   ⚠️ BM25 non disponible: {e}")
            self.is_initialized = True
    
    def search_bm25(self, query: str, top_k: int = 10) -> List[Tuple[int, float]]:
        """Recherche BM25"""
        if not self.bm25_index or not self.is_initialized:
            return []
        
        try:
            tokenized_query = query.split()
            scores = self.bm25_index.get_scores(tokenized_query)
            
            # Top K
            top_indices = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)[:top_k]
            return [(idx, scores[idx]) for idx in top_indices if scores[idx] > 0]
        except:
            return []
    
    def search_vector(self, query: str, top_k: int = 10) -> List[Tuple[int, float]]:
        """Recherche vectorielle"""
        try:
            results = self.rag.collection.query(
                query_texts=[query],
                n_results=top_k,
                include=["distances"]
            )
            
            if not results or not results.get('documents') or not results['documents'][0]:
                return []
            
            # Récupérer les indices des documents
            # Note: ChromaDB ne donne pas directement les indices, on utilise les métadatas
            indices = []
            distances = results['distances'][0] if results.get('distances') else []
            for i, doc in enumerate(results['documents'][0]):
                # Trouver l'index dans la collection
                try:
                    all_docs = self.rag.collection.get()
                    idx = all_docs['documents'].index(doc) if doc in all_docs['documents'] else -1
                    if idx >= 0:
                        indices.append((idx, distances[i] if distances else 1.0))
                except:
                    pass
            
            return indices
        except:
            return []
    
    def hybrid_search(self, query: str, top_k: int = TOP_K_FINAL) -> List[Dict[str, Any]]:
        """
        Recherche hybride combinant vectorielle et BM25
        """
        # 1. Recherche vectorielle
        vector_results = self.search_vector(query, top_k=TOP_K_VECTOR)
        vector_scores = {idx: 1.0 / (dist + 0.1) for idx, dist in vector_results}
        
        # 2. Recherche BM25
        bm25_results = self.search_bm25(query, top_k=TOP_K_VECTOR)
        bm25_scores = {idx: score for idx, score in bm25_results}
        
        # 3. Fusion des scores
        combined_scores = defaultdict(float)
        all_indices = set(vector_scores.keys()) | set(bm25_scores.keys())
        
        for idx in all_indices:
            # Normaliser les scores
            vec_score = vector_scores.get(idx, 0)
            bm25_score = bm25_scores.get(idx, 0)
            
            # Normalisation BM25 (entre 0 et 1)
            if self.bm25_index and self.documents:
                max_bm25 = max(bm25_scores.values()) if bm25_scores else 1
                bm25_norm = bm25_score / max_bm25 if max_bm25 > 0 else 0
            else:
                bm25_norm = 0
            
            # Score combiné
            combined_scores[idx] = (VECTOR_WEIGHT * vec_score) + (BM25_WEIGHT * bm25_norm)
        
        # 4. Trier par score
        sorted_indices = sorted(combined_scores.items(), key=lambda x: x[1], reverse=True)[:top_k]
        
        # 5. Récupérer les documents
        results = []
        all_docs = self.rag.collection.get()
        
        for idx, score in sorted_indices:
            if idx < len(all_docs['documents']):
                doc = all_docs['documents'][idx]
                source = all_docs['metadatas'][idx]['source'] if all_docs.get('metadatas') else "inconnu"
                results.append({
                    'content': doc,
                    'source': source,
                    'score': score,
                    'type': 'hybrid'
                })
        
        return results
    
    def format_context(self, results: List[Dict[str, Any]]) -> str:
        """Formate les résultats pour le prompt"""
        if not results:
            return ""
        
        context_parts = []
        for i, r in enumerate(results):
            prefix = "✅" if r.get('score', 0) > 0.5 else "📌"
            context_parts.append(f"{prefix} {r['content']}")
        
        return "\n\n".join(context_parts)
