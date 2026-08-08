"""
Module principal de l'assistant
Contexte renforcé
"""

import requests
import json
import re
import time
from typing import Dict, Any

from .config import OLLAMA_API_URL, MODEL_CHAT, SYSTEM_PROMPT, TOP_K_RESULTS
from .rag import RAGEngine


class ABCAssistant:
    def __init__(self):
        self.ollama_url = OLLAMA_API_URL
        self.model = MODEL_CHAT
        self.system_prompt = SYSTEM_PROMPT
        self.rag_engine = RAGEngine()
        self.memory = []
        self.stats = {
            "total_requests": 0,
            "rag_requests": 0,
            "greeting_requests": 0,
            "avg_response_time": 0
        }
    
    def _is_greeting(self, message: str) -> bool:
        greetings = [
            "bonjour", "salut", "coucou", "hello", "hi", "bonsoir",
            "ça va", "comment ça va", "tu vas bien", "comment allez-vous",
            "merci", "merci beaucoup", "au revoir", "à bientôt", "bye"
        ]
        msg = message.lower().strip()
        for g in greetings:
            if msg == g or msg.startswith(g + " "):
                return True
        return False
    
    def _need_rag(self, message: str) -> bool:
        if self._is_greeting(message):
            return False
        
        keywords = [
            "forfait", "prix", "tarif", "combien", "payer", "facture",
            "paiement", "mobile money", "service client", "contact",
            "téléphone", "email", "changer", "résilier", "promotion",
            "réduction", "offre", "étudiant", "partenaire", "sim",
            "duplicata", "perte", "mot de passe", "compte", "roaming",
            "international", "internet", "data", "5G", "4G", "business",
            "familial", "essential", "basic", "standard", "premium",
            "ultimate", "abonnement", "connexion", "lent", "rapide"
        ]
        msg = message.lower()
        for kw in keywords:
            if kw in msg:
                return True
        return False
    
    def chat(self, message: str, use_rag: bool = None) -> Dict[str, Any]:
        try:
            if self._is_greeting(message):
                self.stats["greeting_requests"] += 1
                return {
                    "success": True,
                    "response": "Bonjour ! Comment puis-je vous aider ?",
                    "rag_used": False,
                    "context": None
                }
            
            if use_rag is None:
                use_rag = self._need_rag(message)
            
            messages = [{"role": "system", "content": self.system_prompt}]
            context = ""
            rag_used = False
            
            if use_rag:
                self.stats["rag_requests"] += 1
                rag_results = self.rag_engine.search(message, top_k=TOP_K_RESULTS)
                
                if rag_results:
                    # Contexte clair et structuré
                    context = self.rag_engine.format_context(rag_results)
                    messages.append({
                        "role": "system",
                        "content": f"""CONTEXTE OBLIGATOIRE - TU DOIS UTILISER CES INFORMATIONS :

{context}

RÈGLES :
1. Réponds UNIQUEMENT avec les informations ci-dessus
2. Si la question n'est pas couverte, dis "Je ne sais pas"
3. Ne rajoute JAMAIS d'informations personnelles"""
                    })
                    rag_used = True
                else:
                    messages.append({
                        "role": "system",
                        "content": "Aucune information trouvée. Réponds 'Je ne sais pas'."
                    })
            
            messages.append({"role": "user", "content": message})
            
            payload = {
                "model": self.model,
                "messages": messages,
                "stream": False,
                "temperature": 0.0,
                "num_predict": 80,
                "top_p": 0.9,
                "repeat_penalty": 1.2,
                "stop": ["CONTEXTE", "RÈGLES"]
            }
            
            response = requests.post(
                f"{self.ollama_url}/chat",
                json=payload,
                timeout=180
            )
            response.raise_for_status()
            result = response.json()
            
            response_text = result["message"]["content"]
            
            # Nettoyage
            response_text = re.sub(r'(D\'après|d\'après|Selon|selon)\s+(le document|nos documents|la source)', '', response_text)
            response_text = re.sub(r'\s+', ' ', response_text).strip()
            
            self.stats["total_requests"] += 1
            
            return {
                "success": True,
                "response": response_text,
                "rag_used": rag_used,
                "context": context if context else None
            }
            
        except requests.exceptions.Timeout:
            return {
                "success": False,
                "response": "Je suis désolée, la réponse prend trop de temps. Pouvez-vous reformuler ?",
                "error": "timeout"
            }
        except Exception as e:
            return {
                "success": False,
                "response": "Je suis désolée, une erreur s'est produite.",
                "error": str(e)
            }
    
    def get_stats(self) -> Dict[str, Any]:
        return {
            "total_requests": self.stats["total_requests"],
            "rag_requests": self.stats["rag_requests"],
            "greeting_requests": self.stats["greeting_requests"],
            "avg_response_time": f"{self.stats['avg_response_time']:.2f}s"
        }
    
    def clear_memory(self):
        self.memory = []
    
    def get_memory_size(self) -> int:
        return len(self.memory)
