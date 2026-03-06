# AegisAI Platform - Run Guide

This document provides step-by-step instructions to set up and run the AegisAI platform from scratch in **Local Offline Mode**.

---

## 1. System Requirements
- **Python:** 3.10 or higher.
- **Node.js:** v18 or higher (for the frontend).
- **Ollama:** Installed and running (for offline LLM & Embeddings).

---

## 2. Setting Up Local Models (Ollama)
AegisAI is configured to run entirely local to avoid API costs and data privacy leaks.

1. **Download Ollama:** Visit [ollama.com](https://ollama.com) to download and install.
2. **Pull Required Models:** Run these commands in your console:
   ```bash
   # Reasoning Engine
   ollama pull llama3
   
   # Embedding Engine (for search)
   ollama pull nomic-embed-text
   ```

---

## 3. Environment Setup
1. **Initialize Virtual Environment:**
   ```powershell
   python -m venv .venv
   .venv\Scripts\activate
   ```
2. **Install Backend Dependencies:**
   ```powershell
   pip install -r requirements.txt
   pip install llama-index-llms-ollama llama-index-embeddings-ollama duckduckgo-search
   ```
3. **Configure Environment Variables:**
   Ensure your `.env` file in the root directory contains the following:
   ```text
   USE_LOCAL_LLM=true
   ```

---

## 4. Ingesting Knowledge
Before querying the system, you must populate the Knowledge Base.

1. **Add Documents:** Place your `.txt` or `.pdf` files in the `data/documents/` folder.
2. **Run Ingestion:**
   ```powershell
   # IMPORTANT: Run from the root directory
   python ingest.py
   ```
   *This will build the Vector DB and the Knowledge Graph.*

---

## 5. Running the Application

### **Step A: Start Backend (Root Directory)**
```powershell
uvicorn api.main:app --reload
```
*Wait for the message: `Uvicorn running on http://127.0.0.1:8000`*

### **Step B: Start Frontend (frontend/ Directory)**
1. Open a **new terminal**.
2. Run the following:
   ```powershell
   cd frontend
   npm install   # (First time only)
   npm run dev
   ```
*Open your browser to `http://localhost:5173`*

---

## 6. Features to Try
- **Chat:** Ask questions about your documents.
- **Thinking Process:** Watch the agentic "thoughts" pulse in the UI.
- **Graph View:** Visualize relationships extracted from your data.
- **Web Search Toggle:** Enable the Globe icon to fetch latest news along with private data.

---

**Motto:** *Verify // Reason // Protect*
**Aim:** *Reliable Intelligence through Verifiable Reasoning.*
