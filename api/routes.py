from fastapi import APIRouter, HTTPException
from core.mcp import MCPRequest, MCPResponse, MCPContext, ContextType
from agents.orchestrator import OrchestratorAgent
from core.protocol import AgentTask, AgentRole

router = APIRouter()
orchestrator = OrchestratorAgent()

@router.post("/query", response_model=MCPResponse)
async def query_endpoint(request: MCPRequest):
    contexts = []
    search_enabled = request.constraints.get("search_enabled", False)
    
    try:
        # Execute the agentic workflow
        task_desc = f"{request.query} (Web Search: {'Enabled' if search_enabled else 'Disabled'})"
        task = AgentTask(
            description=task_desc, 
            assigned_to=AgentRole.ORCHESTRATOR
        )
        # Pass the original query and search preference via context
        task.subtasks = [AgentTask(description=request.query, assigned_to=AgentRole.PLANNER)]
        
        final_response = await orchestrator.execute_task(task)
        
        # Add the final result as a context of type AGENT_RESPONSE (or repurposed DOCUMENTS)
        contexts.append(MCPContext(
            type=ContextType.DOCUMENTS,
            content=[final_response],
            metadata={"source": "orchestrator", "agentic": True}
        ))
    except Exception as e:
        # If execution fails, return the error in context
         contexts.append(MCPContext(
            type=ContextType.DOCUMENTS,
            content=[f"Agentic Execution Error: {str(e)}"],
            metadata={"error": True}
        ))
        
    return MCPResponse(
        contexts=contexts,
        original_request=request
    )

@router.get("/graph")
async def get_graph():
    from services.graph_store import graph_service
    import networkx as nx
    
    nodes = [{"id": node, "label": node, **data} for node, data in graph_service.graph.nodes(data=True)]
    edges = [{"source": u, "target": v, "label": data.get("relation", "related_to")} 
             for u, v, data in graph_service.graph.edges(data=True)]
    
    return {"nodes": nodes, "links": edges}
