from llama_index.llms.openai import OpenAI
from llama_index.llms.ollama import Ollama
from llama_index.core import Settings
from llama_index.embeddings.ollama import OllamaEmbedding
from core.config import settings
import os

class LLMService:
    def __init__(self):
        self.use_local = settings.USE_LOCAL_LLM
        
        # Configure Local Embeddings
        if self.use_local:
            try:
                # Using Ollama for embeddings as well (requires ollama pull nomic-embed-text)
                self.embed_model = OllamaEmbedding(model_name="nomic-embed-text")
                Settings.embed_model = self.embed_model
                print("✅ Using Local Embeddings (Ollama: nomic-embed-text)")
            except Exception as e:
                print(f"⚠️ Could not load ollama embeddings: {e}")

        # Configure LLM
        if not self.use_local and settings.OPENAI_API_KEY and "sk-" in settings.OPENAI_API_KEY:
            try:
                self.llm = OpenAI(api_key=settings.OPENAI_API_KEY, model="gpt-4o")
                print("🚀 Using OpenAI (GPT-4o)")
            except Exception:
                self._setup_local_llm()
        else:
            self._setup_local_llm()
        
        Settings.llm = self.llm

    def _setup_local_llm(self):
        print("🏠 Falling back to Local Model (Ollama/Llama3)...")
        self.llm = Ollama(model="llama3", request_timeout=120.0)
        self.use_local = True

    def get_llm(self):
        return self.llm

llm_service = LLMService()
