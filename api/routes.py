from fastapi import APIRouter, HTTPException
from core.mcp import MCPRequest, MCPResponse, MCPContext, ContextType
from services.vector_store import vector_service

router = APIRouter()

@router.post("/query", response_model=MCPResponse)
async def query_endpoint(request: MCPRequest):
    # Placeholder implementation
    contexts = []
    
    if ContextType.DOCUMENTS in request.context_types:
        try:
            # Retrieve documents (assuming query is passed)
            retriever = vector_service.get_retriever()
            nodes = retriever.retrieve(request.query)
            contexts.append(MCPContext(
                type=ContextType.DOCUMENTS,
                content=[node.text for node in nodes],
                metadata={"count": len(nodes)}
            ))
        except Exception as e:
            # If retrieval fails (e.g. empty index), just return empty context
             contexts.append(MCPContext(
                type=ContextType.DOCUMENTS,
                content=[f"Error retrieving documents: {str(e)}"],
                metadata={"error": True}
            ))
        
    return MCPResponse(
        contexts=contexts,
        original_request=request
    )
