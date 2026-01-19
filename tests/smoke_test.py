import sys
import os

# Add project root to path
sys.path.append(os.getcwd())

from core.config import settings
from core.mcp import MCPRequest
from services.vector_store import vector_service
from services.graph_store import graph_service
from services.cache_service import cache_service
from agents.retriever import RetrieverAgent
from agents.graph_agent import GraphAgent
from agents.planner import PlannerAgent
from api.main import app

def test_imports():
    print("Testing imports...")
    assert settings.PROJECT_NAME == "AegisAI"
    assert app is not None
    print("Imports OK.")

def test_services():
    print("Testing services...")
    # Test Graph
    graph_service.add_entity("Entity1", {"type": "test"})
    graph_service.add_entity("Entity2", {"type": "test"})
    graph_service.add_relationship("Entity1", "Entity2", "RELATED")
    neighbors = graph_service.get_neighbors("Entity1")
    assert len(neighbors) == 1
    
    # Test Cache
    cache_service.set("test_prompt", "test_response")
    cached = cache_service.get("test_prompt")
    assert cached == "test_response"
    print("Services OK.")

def test_agents():
    print("Testing agents...")
    retriever = RetrieverAgent()
    graph = GraphAgent()
    planner = PlannerAgent()
    assert retriever.role == "retriever"
    assert graph.role == "graph"
    assert planner.role == "planner"
    print("Agents OK.")

if __name__ == "__main__":
    try:
        test_imports()
        test_services()
        test_agents()
        print("Full System Smoke Test PASSED")
    except Exception as e:
        print(f"Smoke Test FAILED: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
