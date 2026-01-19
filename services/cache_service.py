import sqlite3
import hashlib
import json
from typing import Optional, Dict, Any

class CacheService:
    def __init__(self, db_path: str = "cache.db"):
        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        self.create_table()

    def create_table(self):
        cursor = self.conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS prompt_cache (
                hash TEXT PRIMARY KEY,
                response TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        self.conn.commit()

    def _generate_hash(self, prompt: str, **kwargs) -> str:
        data = prompt + json.dumps(kwargs, sort_keys=True)
        return hashlib.sha256(data.encode()).hexdigest()

    def get(self, prompt: str, **kwargs) -> Optional[str]:
        prompt_hash = self._generate_hash(prompt, **kwargs)
        cursor = self.conn.cursor()
        cursor.execute('SELECT response FROM prompt_cache WHERE hash = ?', (prompt_hash,))
        result = cursor.fetchone()
        return result[0] if result else None

    def set(self, prompt: str, response: str, **kwargs):
        prompt_hash = self._generate_hash(prompt, **kwargs)
        cursor = self.conn.cursor()
        cursor.execute('INSERT OR REPLACE INTO prompt_cache (hash, response) VALUES (?, ?)', 
                       (prompt_hash, response))
        self.conn.commit()

cache_service = CacheService()
