from agents.base import BaseAgent
from core.protocol import AgentRole, AgentMessage, MessageType, AgentTask
from typing import Dict, Any, List

class PlannerAgent(BaseAgent):
    def __init__(self):
        super().__init__(role=AgentRole.PLANNER)

    async def process_message(self, message: AgentMessage) -> AgentMessage:
        if message.type == MessageType.TASK_ASSIGNMENT:
            goal = message.content.get("goal")
            plan = self._create_plan(goal)
            return self.create_response(message, {"plan": plan}, MessageType.TASK_RESULT)
            
        return self.create_response(message, {"error": "Unsupported message type"}, MessageType.ERROR)

    async def execute_task(self, task: AgentTask) -> Any:
        return self._create_plan(task.description)

    def _create_plan(self, goal: str) -> List[Dict[str, Any]]:
        # Placeholder for LLM-based planning
        # Ideally, this would use the LLM to decompose the goal
        return [
            {"step": 1, "description": f"Analyze goal: {goal}", "agent": "orchestrator"},
            {"step": 2, "description": "Retrieve relevant context", "agent": "retriever"},
            {"step": 3, "description": "Verify info", "agent": "verifier"}
        ]
