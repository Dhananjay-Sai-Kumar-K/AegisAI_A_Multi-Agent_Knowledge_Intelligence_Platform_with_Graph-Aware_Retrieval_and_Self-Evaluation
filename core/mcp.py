from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from enum import Enum

class ContextType(str, Enum):
    DOCUMENTS = "docs"
    GRAPH = "graph"
    MEMORY = "memory"
    SEARCH = "search"

class MCPRequest(BaseModel):
    query: str
    context_types: List[ContextType] = Field(default_factory=lambda: [ContextType.DOCUMENTS])
    constraints: Dict[str, Any] = Field(default_factory=dict)
    
class MCPContext(BaseModel):
    type: ContextType
    content: Any
    metadata: Dict[str, Any] = Field(default_factory=dict)

class MCPResponse(BaseModel):
    contexts: List[MCPContext]
    original_request: MCPRequest
