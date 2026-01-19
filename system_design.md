# AegisAI System Design Document

## 1. Executive Summary

**AegisAI** is an advanced Enterprise Multi-Agent Knowledge Intelligence Platform designed to retrieve, reason over, and verify information from disparate institutional data sources. Unlike traditional RAG (Retrieval-Augmented Generation) systems that rely solely on vector similarity, AegisAI utilizes a graph-aware multi-agent architecture to perform deep relational reasoning and self-evaluation, ensuring high fidelity and reduced hallucinations in generated responses.

## 2. System Architecture

The system is built on a modular **Multi-Agent Architecture** where specialized agents collaborate under the guidance of a central Orchestrator. The interaction follows a Hub-and-Spoke model with the Orchestrator as the hub.

### High-Level Architecture Diagram

```mermaid
graph TD
    User([User]) <--> Client[Frontend Client (React)]
    Client <--> API[FastAPI Gateway]
    
    subgraph "Agentic Core (Backend)"
        API <--> Orch[Orchestrator Agent]
        
        Orch <--> Planner[Planner Agent]
        Orch <--> Retriever[Retriever Agent]
        Orch <--> GraphAg[Graph Agent]
        Orch <--> Verifier[Verifier Agent]
    end
    
    subgraph "Data Layer"
        Retriever <--> VDB[(Vector DB - Chroma)]
        GraphAg <--> GDB[(Graph DB - NetworkX)]
        Ingest[Ingestion Service] --> VDB & GDB
    end
```

### Architectural Patterns
- **Agentic Orchestration:** Centralized control flow where the Orchestrator delegates sub-tasks to specialized agents (Planner, Retriever, Graph, Verifier).
- **GraphRAG:** Hybrid retrieval strategy combining semantic vector search with knowledge graph traversal.
- **Microservice-Ready:** While currently monolithic, the clear separation of agents and services allows for future decomposition into microservices.

## 3. Technology Stack

### Frontend (Client Layer)
- **Framework:** **React 19** (via **Vite**) - For a high-performance, modern UI.
- **Styling:** **Tailwind CSS** - Utility-first styling for rapid UI development.
- **State/Animations:** **Framer Motion** - For smooth, dynamic interactions.
- **HTTP Client:** **Axios** - For communicating with the FastAPI backend.
- **Icons:** **Lucide React**.

### Backend (Server Layer)
- **Runtime:** **Python 3.10+**.
- **API Framework:** **FastAPI** - High-performance, async-ready REST API.
- **Server:** **Uvicorn** - ASGI server implementation.
- **Configuration:** **Pydantic Settings** & **Python-Dotenv**.

### AI & Data Intelligence
- **RAG Framework:** **LlamaIndex** - Connects LLMs to data sources.
- **Vector Database:** **ChromaDB** - Local/Server-based vector storage for semantic search.
- **Graph Database:** **NetworkX** (Prototype) / Neo4j (Planned) - For modeling relationships between data points.
- **Orchestration:** Custom `Agent` classes and **LangChain/LangGraph**.
- **Protocol:** **MCP (Model Context Protocol)** - Standardized context exchange.

## 4. Component Design

### 4.1. Core Agents
The intelligence of AegisAI lies in its specialized agents, found in `agents/`:

1.  **Orchestrator Agent (`orchestrator.py`)**:
    *   **Role:** The brain of the operation. Receives user queries, manages the lifecycle of a request, and routes tasks to other agents.
    *   **Mechanism:** Uses `AgentTask` and `AgentMessage` protocols to assign work and aggregate results.

2.  **Planner Agent (`planner.py`)**:
    *   **Role:** Decomposes complex user queries into a logical execution plan (step-by-step sub-tasks).
    *   **Output:** A structured plan that the Orchestrator executes.

3.  **Retriever Agent (`retriever.py`)**:
    *   **Role:** Specialized in dense vector retrieval.
    *   **Tool:** Interface to `VectorStore` (ChromaDB). Retrieves raw text chunks based on semantic similarity.

4.  **Graph Agent (`graph_agent.py`)**:
    *   **Role:** Navigates the knowledge graph to find connections and multi-hop relationships.
    *   **Tool:** Interface to `GraphStore` (NetworkX).

5.  **Verifier Agent**:
    *   **Role:** Performs "LLM-as-a-Judge" evaluation. It checks the final answer against retrieved context to ensure faithfulness and accuracy before sending it to the user.

### 4.2. Communication Protocol (`core/protocol.py`)
Agents communicate using a strict typed schema powered by Pydantic:
- **`AgentMessage`**: The standard envelope for all inter-agent communication (Sender, Receiver, Content, Timestamp).
- **`AgentTask`**: Represents a unit of work with status (Pending, In Progress, Completed, Failed).
- **`AgentRole`**: Enum defining the identity of each agent.

### 4.3. Data Services (`services/`)
Abstraction layers preventing direct dependency on specific database implementations:
- **`VectorService`**: Manages embeddings and functionality for ChromaDB.
- **`GraphService`**: Manages node/edge operations for the Knowledge Graph.
- **`CacheService`**: Redis-based caching (planned) to store frequent query results.

## 5. Application Data Flow

1.  **Ingestion:**
    *   Documents are processed via `ingest.py`.
    *   Text is chunked and embedded into **ChromaDB**.
    *   Entities and relationships are extracted and stored in **NetworkX**.

2.  **Query Execution:**
    *   **Step 1:** User submits a query via the React Frontend.
    *   **Step 2:** FastAPI endpoint (`api/routes.py`) receives the request and forwards it to the `Orchestrator`.
    *   **Step 3:** `Orchestrator` consults the `Planner` to break down the query.
    *   **Step 4:** Based on the plan, `Orchestrator` triggers `Retriever` (for context) and `Graph Agent` (for relationships).
    *   **Step 5:** Results are aggregated and synthesized into a response.
    *   **Step 6:** `Verifier` checks the response context.
    *   **Step 7:** Validated response is returned to the Frontend.

## 6. Directory Structure Overview

```text
/AegisAI
├── agents/           # Specialized Agent Logic (Brain)
├── api/              # API Endpoints (Gateway)
├── core/             # System Protocols & Configs (Nervous System)
├── services/         # Database Drivers & Tools (Limbs)
├── frontend/         # React Application (Face)
├── data/             # Persistent Storage (Chroma/Graph)
└── evaluation/       # Performance Testing
```
