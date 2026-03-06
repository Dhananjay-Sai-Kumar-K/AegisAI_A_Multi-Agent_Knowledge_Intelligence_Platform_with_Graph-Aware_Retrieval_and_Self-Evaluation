from agents.base import BaseAgent
from core.protocol import AgentRole, AgentMessage, MessageType, AgentTask
from services.llm_service import llm_service
from typing import Dict, Any, List
import json

class PlannerAgent(BaseAgent):
    def __init__(self):
        super().__init__(role=AgentRole.PLANNER)
        self.llm = llm_service.get_llm()

    async def process_message(self, message: AgentMessage) -> AgentMessage:
        if message.type == MessageType.TASK_ASSIGNMENT:
            goal = message.content.get("goal")
            plan = await self._create_plan(goal)
            return self.create_response(message, {"plan": plan}, MessageType.TASK_RESULT)
            
        return self.create_response(message, {"error": "Unsupported message type"}, MessageType.ERROR)

    async def execute_task(self, task: AgentTask) -> Any:
        return await self._create_plan(task.description)

    async def _create_plan(self, goal: str) -> List[Dict[str, Any]]:
        # Check if search is explicitly enabled in the task description or by keywords
        is_search_forced = "(Web Search: Enabled)" in goal
        is_search_query = any(word in goal.lower() for word in ["news", "latest", "current", "today", "yesterday", "recent", "who is", "what is"])
        
        prompt = f"""
        You are the Planner Agent for AegisAI. Your job is to decompose a user query into steps.
        
        Available Agents:
        - {AgentRole.RETRIEVER}: For semantic search in local documents.
        - {AgentRole.GRAPH}: For finding relationships and connections in the Knowledge Graph.
        - {AgentRole.SEARCH}: For real-time web news and latest info. 
        - {AgentRole.ORCHESTRATOR}: For synthesizing the final answer.

        Guidelines:
        - IF Search is FORCED ({is_search_forced}) OR is a recent info query ({is_search_query}), you MUST use {AgentRole.SEARCH}.
        - Always use {AgentRole.RETRIEVER} to maintain institutional memory.
        - Use {AgentRole.GRAPH} to find connections between entities in the query.

        Goal: {goal}

        Return ONLY a JSON list of steps.
        """
        
        try:
            response = await self.llm.acomplete(prompt)
            # Basic JSON extraction from response string
            content = response.text.strip()
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0].strip()
            elif "```" in content:
                content = content.split("```")[1].split("```")[0].strip()
            
            plan = json.loads(content)
            return plan
        except Exception as e:
            print(f"Error in LLM planning: {e}. Falling back to default plan.")
            return [
                {"step": 1, "description": f"Analyze goal: {goal}", "agent": AgentRole.ORCHESTRATOR},
                {"step": 2, "description": "Retrieve semantic context", "agent": AgentRole.RETRIEVER},
                {"step": 3, "description": "Verify info", "agent": AgentRole.ORCHESTRATOR}
            ]
