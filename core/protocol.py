from pydantic import BaseModel, Field, UUID4
from typing import List, Dict, Any, Optional, Union
from enum import Enum
import uuid
from datetime import datetime

class AgentRole(str, Enum):
    ORCHESTRATOR = "orchestrator"
    RETRIEVER = "retriever"
    GRAPH = "graph"
    PLANNER = "planner"
    VERIFIER = "verifier"
    SEARCH = "search"

class MessageType(str, Enum):
    TASK_ASSIGNMENT = "task_assignment"
    TASK_RESULT = "task_result"
    QUERY = "query"
    INFO = "info"
    ERROR = "error"

class AgentMessage(BaseModel):
    message_id: UUID4 = Field(default_factory=uuid.uuid4)
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    sender: AgentRole
    receiver: AgentRole
    type: MessageType
    content: Dict[str, Any]
    correlation_id: Optional[UUID4] = None

class TaskStatus(str, Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"

class AgentTask(BaseModel):
    task_id: UUID4 = Field(default_factory=uuid.uuid4)
    description: str
    assigned_to: AgentRole
    status: TaskStatus = TaskStatus.PENDING
    result: Optional[Any] = None
    subtasks: List['AgentTask'] = []

class AgentMemory(BaseModel):
    """Short-term memory for an agent during a session."""
    session_id: str
    messages: List[AgentMessage] = []
    context: Dict[str, Any] = {}
