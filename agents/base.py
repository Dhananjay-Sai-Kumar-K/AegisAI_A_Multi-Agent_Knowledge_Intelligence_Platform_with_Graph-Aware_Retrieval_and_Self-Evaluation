from abc import ABC, abstractmethod
from typing import List, Dict, Any
from core.protocol import AgentRole, AgentMessage, MessageType, AgentTask, AgentMemory

class BaseAgent(ABC):
    def __init__(self, role: AgentRole):
        self.role = role
        self.memory = AgentMemory(session_id="default") # Session ID would be dynamic in prod

    @abstractmethod
    async def process_message(self, message: AgentMessage) -> AgentMessage:
        """Process an incoming message and return a response."""
        pass

    @abstractmethod
    async def execute_task(self, task: AgentTask) -> Any:
        """Execute a specific task assigned to this agent."""
        pass

    def create_response(self, original_message: AgentMessage, content: Dict[str, Any], type: MessageType = MessageType.INFO) -> AgentMessage:
        """Helper to create a response message."""
        return AgentMessage(
            sender=self.role,
            receiver=original_message.sender,
            type=type,
            content=content,
            correlation_id=original_message.message_id
        )
