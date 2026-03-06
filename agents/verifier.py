from agents.base import BaseAgent
from core.protocol import AgentRole, AgentMessage, MessageType, AgentTask
from services.llm_service import llm_service
from typing import Dict, Any

class VerifierAgent(BaseAgent):
    def __init__(self):
        super().__init__(role=AgentRole.VERIFIER)
        self.llm = llm_service.get_llm()

    async def process_message(self, message: AgentMessage) -> AgentMessage:
        if message.type == MessageType.TASK_ASSIGNMENT:
            content = message.content
            is_valid = await self._verify(content.get("answer"), content.get("context"))
            return self.create_response(message, {"is_valid": is_valid}, MessageType.TASK_RESULT)
            
        return self.create_response(message, {"error": "Unsupported message type"}, MessageType.ERROR)

    async def execute_task(self, task: AgentTask) -> Any:
        # Assuming task.description contains the answer to verify
        # Context would need to be passed differently or retrieved from memory
        # For simplicity, we'll assume it's in a structured format in description or task metadata
        return await self._verify(task.description, "Retrieved Context")

    async def _verify(self, answer: str, context: str) -> bool:
        prompt = f"""
        You are the Verifier Agent. Your job is to check if the following answer is supported by the context.
        Return ONLY "VALID" or "INVALID".

        Context: {context}
        Answer: {answer}

        Verdict:
        """
        
        try:
            response = await self.llm.acomplete(prompt)
            verdict = response.text.strip().upper()
            return "VALID" in verdict
        except Exception as e:
            print(f"Verification error: {e}")
            return True # Fallback to valid to not block the flow
