from agents.base import BaseAgent
from agents.planner import PlannerAgent
from agents.retriever import RetrieverAgent
from agents.graph_agent import GraphAgent
from agents.verifier import VerifierAgent
from agents.search_agent import SearchAgent
from services.llm_service import llm_service
from core.protocol import AgentRole, AgentMessage, MessageType, AgentTask, TaskStatus
from typing import Dict, Any, List

class OrchestratorAgent(BaseAgent):
    def __init__(self):
        super().__init__(role=AgentRole.ORCHESTRATOR)
        # Register specialized agents
        self.agents = {
            AgentRole.PLANNER: PlannerAgent(),
            AgentRole.RETRIEVER: RetrieverAgent(),
            AgentRole.GRAPH: GraphAgent(),
            AgentRole.VERIFIER: VerifierAgent(),
            AgentRole.SEARCH: SearchAgent()
        }
        self.llm = llm_service.get_llm()

    async def process_message(self, message: AgentMessage) -> AgentMessage:
        if message.type == MessageType.QUERY:
            goal = message.content.get("query")
            task = AgentTask(description=goal, assigned_to=AgentRole.ORCHESTRATOR)
            result = await self.execute_task(task)
            return self.create_response(message, {"result": result}, MessageType.TASK_RESULT)
        
        return self.create_response(message, {"status": "received", "action": "routing"}, MessageType.INFO)

    async def execute_task(self, task: AgentTask) -> Any:
        print(f"[{self.role}] Starting task: {task.description}")
        
        # 1. Ask Planner for a route
        planner = self.agents[AgentRole.PLANNER]
        plan = await planner.execute_task(task)
        
        results = {}
        context = ""

        # 2. Execute plan steps
        for step in plan:
            agent_role = step.get("agent")
            description = step.get("description")
            
            print(f"[{self.role}] Agent Process: {description} via {agent_role}")
            
            if agent_role == AgentRole.ORCHESTRATOR:
                continue

            agent = self.agents.get(agent_role)
            if agent:
                subtask = AgentTask(description=task.description, assigned_to=agent_role)
                step_result = await agent.execute_task(subtask)
                results[agent_role] = step_result
                
                if agent_role == AgentRole.RETRIEVER:
                    context += f"\nRetrieved Knowledge:\n{step_result}\n"
                elif agent_role == AgentRole.GRAPH:
                    context += f"\nGraph Insights:\n{step_result}\n"
                elif agent_role == AgentRole.SEARCH:
                    context += f"\nWeb Search Results (Real-time):\n{step_result}\n"

        # 3. Final Synthesis
        print(f"[{self.role}] Synthesizing multi-modal results...")
        final_answer = await self._synthesize(task.description, results)
        
        # 4. Verification
        print(f"[{self.role}] Verifying faithfulness...")
        verifier = self.agents[AgentRole.VERIFIER]
        subtask = AgentTask(description=final_answer, assigned_to=AgentRole.VERIFIER)
        # Pass context for verification
        is_valid = await verifier._verify(final_answer, context)
        
        if not is_valid:
            return f"⚠️ [Self-Evaluation: Hallucination Detected]\nThe generated response could not be fully verified against internal sources. Please treat with caution:\n\n{final_answer}"

        return final_answer

    async def _synthesize(self, query: str, results: Dict[str, Any]) -> str:
        retrieval = results.get(AgentRole.RETRIEVER, "No specific documents found.")
        graph = results.get(AgentRole.GRAPH, "No relationship data found.")
        search = results.get(AgentRole.SEARCH, "No real-time web results found.")
        
        prompt = f"""
        You are the Synthesis Agent for AegisAI. Your job is to create a comprehensive answer.
        You have three sources of information:
        1. Contextual Documents (Semantic Search)
        2. Knowledge Graph Relationships (Entity connections)
        3. Web Search (Latest News/Real-time context)

        Query: {query}

        Source 1 (Documents):
        {retrieval}

        Source 2 (Graph):
        {graph}

        Source 3 (Web Search):
        {search}

        Create a natural, detailed, and accurate response. 
        - If the query asks for latest news or current events, prioritize Source 3.
        - Use Source 1 and 2 for deep institutional or historical context.
        - Combine all sources for a high-fidelity answer.

        Final Response:
        """
        
        try:
            response = await self.llm.acomplete(prompt)
            return response.text.strip()
        except Exception as e:
            print(f"Synthesis error: {e}")
            return f"Based on retrieval: {retrieval}\n\nGraph results: {graph}"
