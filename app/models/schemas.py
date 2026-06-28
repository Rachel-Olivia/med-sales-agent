from enum import Enum
from typing import Any, Optional

from pydantic import BaseModel, Field


class ActionType(str, Enum):
    TOOL = "tool"
    SKILL = "skill"
    FINISH = "finish"


class AgentAction(BaseModel):
    type: ActionType
    name: str
    params: dict[str, Any] = Field(default_factory=dict)
    reasoning: str = ""


class AgentStep(BaseModel):
    turn: int
    thought: str
    action: Optional[AgentAction] = None
    observation: Any = None
    hallucination_score: Optional[float] = None
    hallucination_flags: list[str] = Field(default_factory=list)


class AgentRunRequest(BaseModel):
    goal: str
    region: str = "Western Europe"
    max_turns: Optional[int] = None


class AgentRunResponse(BaseModel):
    goal: str
    steps: list[AgentStep]
    final_answer: Any = None
    turns_used: int
    memory: dict[str, Any] = Field(default_factory=dict)


class WorkflowStage(str, Enum):
    LEAD_DISCOVERY = "lead_discovery"
    NEEDS_ANALYSIS = "needs_analysis"
    SOLUTION_DESIGN = "solution_design"
    DEMO_SCHEDULING = "demo_scheduling"
    NEGOTIATION = "negotiation"
    CLOSING = "closing"


class TargetCriteria(BaseModel):
    region: str = "Western Europe"
    hospital_level: str = "tertiary"
    budget_range: str = "100k-500k EUR"
    decision_cycle: str = "within 3 months"
    keywords: list[str] = Field(default_factory=lambda: ["surgery", "robotics"])


class WorkflowRunRequest(BaseModel):
    criteria: TargetCriteria


class StageResult(BaseModel):
    stage: WorkflowStage
    status: str
    output: Any
    agent_details: Optional[AgentRunResponse] = None


class WorkflowRunResponse(BaseModel):
    criteria: TargetCriteria
    stages: list[StageResult]
    completed_stages: int
    total_stages: int
    final_status: str
    deal_value_eur: Optional[int] = None


class RAGQueryRequest(BaseModel):
    query: str
    top_k: int = 3


class RAGQueryResponse(BaseModel):
    query: str
    results: list[dict[str, Any]]
    context: str


class MCPToolInfo(BaseModel):
    name: str
    description: str
    parameters: dict[str, Any] = Field(default_factory=dict)


class HealthResponse(BaseModel):
    status: str
    version: str
    llm_mode: str
    mcp_tools: int
    skills: int
