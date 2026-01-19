from enum import Enum
from pydantic import BaseModel, Field

class MetricType(str, Enum):
    FAITHFULNESS = "faithfulness"
    RELEVANCE = "relevance"
    GROUNDEDNESS = "groundedness"
    HALLUCINATION = "hallucination_score"

class EvaluationResult(BaseModel):
    metric: MetricType
    score: float = Field(..., description="Score between 0.0 and 1.0")
    reasoning: str = Field(..., description="Explanation for the score")
    passed: bool = Field(..., description="Whether the score meets the threshold")
