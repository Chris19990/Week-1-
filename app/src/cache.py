"""
Système de cache pour l'assistant
Réponses mises en cache pour les requêtes fréquentes
"""

import hashlib
import json
from pathlib import Path
from datetime import datetime, timedelta
from typing import Optional, Dict, Any

from .config import CACHE_DIR, CACHE_TTL, CACHE_ENABLED


class ResponseCache:
    """Cache LRU simple basé sur fichiers"""
    
    def __init__(self):
        self.cache_dir = CACHE_DIR
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.enabled = CACHE_ENABLED
        self.ttl = CACHE_TTL
    
    def _get_key(self, query: str) -> str:
        """Génère une clé de cache unique"""
        return hashlib.md5(query.lower().strip().encode()).hexdigest()
    
    def _get_path(self, key: str) -> Path:
        """Chemin du fichier cache"""
        return self.cache_dir / f"{key}.json"
    
    def get(self, query: str) -> Optional[Dict[str, Any]]:
        """Récupère une réponse du cache"""
        if not self.enabled:
            return None
        
        key = self._get_key(query)
        path = self._get_path(key)
        
        if not path.exists():
            return None
        
        try:
            with open(path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Vérifier l'expiration
            cached_time = datetime.fromisoformat(data['timestamp'])
            if datetime.now() - cached_time > timedelta(seconds=self.ttl):
                path.unlink()
                return None
            
            return data['response']
        except:
            return None
    
    def set(self, query: str, response: Dict[str, Any]):
        """Stocke une réponse dans le cache"""
        if not self.enabled:
            return
        
        key = self._get_key(query)
        path = self._get_path(key)
        
        data = {
            'query': query,
            'response': response,
            'timestamp': datetime.now().isoformat()
        }
        
        try:
            with open(path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except:
            pass
    
    def clear(self):
        """Vide le cache"""
        for path in self.cache_dir.glob("*.json"):
            path.unlink()
    
    def get_stats(self) -> Dict[str, Any]:
        """Statistiques du cache"""
        files = list(self.cache_dir.glob("*.json"))
        return {
            "enabled": self.enabled,
            "size": len(files),
            "ttl": self.ttl,
            "dir": str(self.cache_dir)
        }
