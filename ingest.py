from services.vector_store import vector_service
from services.extraction_service import extraction_service
from llama_index.core import SimpleDirectoryReader
import os
import asyncio

DOCS_DIR = "data/documents"

async def main():
    print(f"🚀 Starting ingestion from {DOCS_DIR}...")
    try:
        if not os.path.exists(DOCS_DIR):
            print(f"❌ Directory {DOCS_DIR} not found.")
            return

        # 1. Load documents
        reader = SimpleDirectoryReader(DOCS_DIR)
        documents = reader.load_data()
        
        # 2. Vector Ingestion
        print(f"📦 Indexing {len(documents)} documents into Vector DB...")
        vector_service.ingest_documents(DOCS_DIR)
        
        # 3. Graph Extraction
        print(f"🕸️ Extracting Knowledge Graph relationships...")
        await extraction_service.extract_and_store_graph(documents)
        
        print(f"✅ Ingestion complete!")
    except Exception as e:
        print(f"❌ Ingestion failed: {e}")

if __name__ == "__main__":
    asyncio.run(main())
