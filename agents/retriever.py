from agents.base import BaseAgent
from core.protocol import AgentRole, AgentMessage, MessageType, AgentTask, AgentMemory
from services.vector_store import vector_service
from typing import Dict, Any

class RetrieverAgent(BaseAgent):
    def __init__(self):
        super().__init__(role=AgentRole.RETRIEVER)

    async def process_message(self, message: AgentMessage) -> AgentMessage:
        if message.type == MessageType.TASK_ASSIGNMENT:
             # Assume content has "query"
            query = message.content.get("query")
            if not query:
                return self.create_response(message, {"error": "No query provided"}, MessageType.ERROR)
            
            # Execute retrieval
            results = await self._retrieve(query)
            return self.create_response(message, {"results": results}, MessageType.TASK_RESULT)
        
        return self.create_response(message, {"error": "Unsupported message type"}, MessageType.ERROR)

    async def execute_task(self, task: AgentTask) -> Any:
        query = task.description
        return await self._retrieve(query)

    async def _retrieve(self, query: str) -> str:
        # Connect to VectorService
        retriever = vector_service.get_retriever()
        nodes = retriever.retrieve(query)
        # Format results
        return "\n\n".join([node.text for node in nodes])
