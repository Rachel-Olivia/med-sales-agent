from fastapi import APIRouter

from app.core.harness import AgentHarness
from app.graph.agent import run_agent
from app.models.schemas import AgentRunRequest, AgentRunResponse

router = APIRouter()


@router.post("/run", response_model=AgentRunResponse)
def run_agent_endpoint(request: AgentRunRequest):
    return run_agent(request.goal, max_turns=request.max_turns)


@router.get("/capabilities")
def get_capabilities():
    harness = AgentHarness()
    return harness.list_capabilities()
