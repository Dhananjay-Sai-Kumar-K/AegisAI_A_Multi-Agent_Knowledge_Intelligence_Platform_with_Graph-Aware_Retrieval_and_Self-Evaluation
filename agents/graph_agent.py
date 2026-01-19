from agents.base import BaseAgent
from core.protocol import AgentRole, AgentMessage, MessageType, AgentTask
from services.graph_store import graph_service
from typing import Dict, Any

class GraphAgent(BaseAgent):
    def __init__(self):
        super().__init__(role=AgentRole.GRAPH)

    async def process_message(self, message: AgentMessage) -> AgentMessage:
        if message.type == MessageType.QUERY:
            query_type = message.content.get("type")
            entity = message.content.get("entity")
            
            if query_type == "neighbors":
                results = graph_service.get_neighbors(entity)
                return self.create_response(message, {"neighbors": results}, MessageType.INFO)
            
            return self.create_response(message, {"error": "Unknown query type"}, MessageType.ERROR)
            
        return self.create_response(message, {"error": "Unsupported message type"}, MessageType.ERROR)

    async def execute_task(self, task: AgentTask) -> Any:
        # Implement complex graph reasoning task here
        pass
