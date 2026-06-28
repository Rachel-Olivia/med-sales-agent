from fastapi import APIRouter

from app.config import get_settings
from app.core.harness import AgentHarness
from app.models.schemas import HealthResponse

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
def health_check():
    harness = AgentHarness()
    settings = get_settings()
    llm_mode = "openai" if settings.openai_api_key else "mock"
    return HealthResponse(
        status="ok",
        version="1.0.0",
        llm_mode=llm_mode,
        mcp_tools=len(harness.mcp.list_tools()),
        skills=len(harness.skills),
    )
