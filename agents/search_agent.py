from agents.base import BaseAgent
from core.protocol import AgentRole, AgentMessage, MessageType, AgentTask
from duckduckgo_search import DDGS
from typing import Dict, Any, List

class SearchAgent(BaseAgent):
    def __init__(self):
        super().__init__(role=AgentRole.SEARCH) # We'll need to add SEARCH to the AgentRole enum
        self.ddgs = DDGS()

    async def process_message(self, message: AgentMessage) -> AgentMessage:
        if message.type == MessageType.TASK_ASSIGNMENT:
            query = message.content.get("query")
            results = await self._search(query)
            return self.create_response(message, {"results": results}, MessageType.TASK_RESULT)
            
        return self.create_response(message, {"error": "Unsupported message type"}, MessageType.ERROR)

    async def execute_task(self, task: AgentTask) -> Any:
        return await self._search(task.description)

    async def _search(self, query: str) -> str:
        """Perform a web search and return a summary of results."""
        print(f"[SearchAgent] Searching web for: {query}")
        try:
            results = self.ddgs.text(query, max_results=5)
            formatted_results = []
            for r in results:
                formatted_results.append(f"Title: {r['title']}\nSnippet: {r['body']}\nSource: {r['href']}\n")
            
            return "\n".join(formatted_results) if formatted_results else "No relevant web results found."
        except Exception as e:
            print(f"Search error: {e}")
            return f"Web search failed: {str(e)}"
