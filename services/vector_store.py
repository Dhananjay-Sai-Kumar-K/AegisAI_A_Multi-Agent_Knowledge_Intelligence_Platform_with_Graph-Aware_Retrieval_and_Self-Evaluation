import chromadb
from llama_index.core import VectorStoreIndex, SimpleDirectoryReader, StorageContext, Settings
from llama_index.vector_stores.chroma import ChromaVectorStore
from llama_index.core import Document
from core.config import settings
from services.llm_service import llm_service
import os

class VectorService:
    def __init__(self):
        # Initialize ChromaDB
        self.chroma_client = chromadb.PersistentClient(path=settings.CHROMA_PERSIST_DIR)
        self.collection = self.chroma_client.get_or_create_collection("aegis_knowledge")
        self.vector_store = ChromaVectorStore(chroma_collection=self.collection)
        self.storage_context = StorageContext.from_defaults(vector_store=self.vector_store)
        self.index = None

    def ingest_documents(self, folder_path: str):
        if not os.path.exists(folder_path):
            raise FileNotFoundError(f"Directory {folder_path} not found.")
            
        documents = SimpleDirectoryReader(folder_path).load_data()
        self.index = VectorStoreIndex.from_documents(
            documents, storage_context=self.storage_context
        )
        return len(documents)

    def get_retriever(self, similarity_top_k: int = 5):
        if self.index is None:
             # Load from storage if exists
            self.index = VectorStoreIndex.from_vector_store(
                self.vector_store, storage_context=self.storage_context
            )
        return self.index.as_retriever(similarity_top_k=similarity_top_k)

vector_service = VectorService()
