# AegisAI System Design Document

## 1. Executive Summary
**AegisAI** is an enterprise-grade Multi-Agent Knowledge Intelligence Platform designed to address the limitations of traditional RAG systems. By employing a multi-agent architecture, AegisAI enables autonomous collaboration between specialized agents to perform complex reasoning, graph-aware retrieval, and self-evaluation. The system leverages the **Model Context Protocol (MCP)** for standardized context exchange and integrates **GraphRAG** capabilities to uncover deep semantic relationships within institutional data.

## 2. System Architecture

The high-level architecture follows a **Hub-and-Spoke Agentic Pattern**, with the **Orchestrator Agent** acting as the central hub managing task distribution and state.

```mermaid
graph TB
    subgraph "External Interface"
        API[FastAPI Gateway]
        Client[Client App / Frontend]
        Client <-->|REST / MCP| API
    end

    subgraph "Orchestration Layer"
        Orch[Orchestrator Agent]
        Protocol[A2A Protocol Common Bus]
        API <--> Orch
    end

    subgraph "Agent Layer"
        Planner[Planner Agent]
        Retriever[Retriever Agent]
        GraphAg[Graph Agent]
        Verifier[Verifier Agent]
        
        Orch <-->|Task Assignment| Planner
        Orch <-->|Task Assignment| Retriever
        Orch <-->|Task Assignment| GraphAg
        Orch <-->|Task Assignment| Verifier
    end

    subgraph "Data & Services Layer"
        VS[Vector Service]
        GS[Graph Service]
        Eval[Eval Pipeline]
        
        Retriever -->|Query| VS
        GraphAg -->|Traversal| GS
        Verifier -->|Judge| Eval
    end

    subgraph "Storage"
        Chroma[(ChromaDB - Vectors)]
        Neo4j[(Neo4j/NetworkX - Graph)]
        VS <--> Chroma
        GS <--> Neo4j
    end
```

## 3. Component Breakdown

### 3.1 Interface Layer (API)
- **Technology**: FastAPI (Python)
- **Role**: Serves as the entry point for external interaction.
- **Key Endpoints**:
    - `POST /query`: Accepts natural language queries wrapped in `MCPRequest`.
    - `POST /ingest`: Triggers the document ingestion pipeline.
- **Protocol**: Implements the **Model Context Protocol (MCP)** to standardize how context (documents, graph nodes) is returned to the LLM or client.

### 3.2 Core Framework (`core/`)
- **A2A Protocol**: Defines the language agents use to speak to each other.
    - **AgentMessage**: Envelope containing sender/receiver, message type (Task, Result, Error), and payload.
    - **AgentTask**: Represents a unit of work with status tracking.
- **Configuration**: Centralized settings for database paths, API keys, and model parameters.

### 3.3 Agent Layer (`agents/`)
Each agent inherits from `BaseAgent` and possesses its own `AgentMemory` for session context.

1.  **Orchestrator Agent**:
    -   **Responsibility**: Traffic controller. Receives the user request, maintains the global state, and routes sub-tasks to specialized agents.
    -   **Logic**: Evaluates the complexity of the query to decide if it needs a simple retrieval or a multi-step plan.

2.  **Planner Agent**:
    -   **Responsibility**: Decomposition of complex implementation goals.
    -   **Logic**: Uses an LLM to break down a high-level query (e.g., "Compare X and Y") into discrete steps ("Retrieve X", "Retrieve Y", "Comparison Analysis").

3.  **Retriever Agent**:
    -   **Responsibility**: Interfaces with the Vector Store.
    -   **Logic**: Converts natural language queries into vector embeddings and performs similarity search using `services.vector_store`.

4.  **Graph Agent** (Prototype):
    -   **Responsibility**: Interfaces with the Knowledge Graph.
    -   **Logic**: Traverses relationships (edges) to find connected concepts that might be semantically relevant but vectorially distant.

5.  **Verifier Agent**:
    -   **Responsibility**: Quality Assurance.
    -   **Logic**: Uses "LLM-as-a-Judge" to evaluate the retrieved context and generated answer against the original query for faithfulness and hallucinations.

### 3.4 Data & Services Layer (`services/`)

-   **Vector Service (`services/vector_store.py`)**:
    -   **Engine**: LlamaIndex + ChromaDB.
    -   **Function**: Handles document parsing, chunking, embedding generation, and persistence.
    -   **Ingestion**: `ingest_documents` reads local folders and updates the index.
    
-   **Graph Service (`services/graph_store.py`)**:
    -   **Engine**: NetworkX (Prototype) / Neo4j (Future).
    -   **Function**: specific knowledge representation.

## 4. Key Workflows

### 4.1 Query Processing Flow
1.  **User** sends a query via API.
2.  **Orchestrator** receives the message.
3.  **Orchestrator** consults **Planner** (optional for simple queries):
    -   Planner returns a multi-step execution plan.
4.  **Orchestrator** delegates to **Retriever** and/or **Graph Agent**:
    -   Retriever fetches top-k similar chunks.
    -   Graph Agent fetches 2-hop neighborhoods.
5.  **Orchestrator** aggregates context.
6.  **Verifier** checks the context relevance.
7.  **Response** is constructed and returned via MCP.

### 4.2 Data Ingestion Flow
1.  System administrator runs ingestion script or API call pointing to a directory.
2.  **Vector Service** uses `SimpleDirectoryReader` to load files.
3.  Text is chunked and embedded using the default LlamaIndex embedding model.
4.  Vectors are stored in `data/aegis_knowledge` (ChromaDB persistence dir).

## 5. Technology Stack

| Layer | Technology |
| :--- | :--- |
| **Language** | Python 3.10+ |
| **Web Framework** | FastAPI, Uvicorn |
| **Reflexion/Orchestration** | Custom A2A Protocol, Pydantic |
| **RAG Engine** | LlamaIndex |
| **Vector Database** | ChromaDB (Local persistent) |
| **Testing** | Pytest |
| **Linting** | Ruff / Black |

## 6. Future Roadmap
-   **LangGraph Integration**: Migration of the custom Orchestrator loop to a compiled logical graph for better state management.
-   **Streaming Support**: Enabling token streaming for real-time user feedback.
-   **Multimodal Support**: Extending ingestion to PDF images and charts. 
