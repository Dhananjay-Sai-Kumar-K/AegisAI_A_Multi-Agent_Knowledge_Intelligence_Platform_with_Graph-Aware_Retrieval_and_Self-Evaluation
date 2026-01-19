from services.vector_store import vector_service
import os

DOCS_DIR = "data/documents"

def main():
    print(f"🚀 Starting ingestion from {DOCS_DIR}...")
    try:
        count = vector_service.ingest_documents(DOCS_DIR)
        print(f"✅ Successfully ingested {count} documents into ChromaDB!")
    except Exception as e:
        print(f"❌ Ingestion failed: {e}")

if __name__ == "__main__":
    main()
