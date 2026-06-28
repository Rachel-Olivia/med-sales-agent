from fastapi import APIRouter

from app.graph.workflow import STAGE_LABELS, run_workflow
from app.models.schemas import WorkflowRunRequest, WorkflowRunResponse

router = APIRouter()


@router.post("/run", response_model=WorkflowRunResponse)
def run_workflow_endpoint(request: WorkflowRunRequest):
    return run_workflow(request.criteria)


@router.get("/stages")
def list_stages():
    return {"stages": [{"id": k.value, "label": v} for k, v in STAGE_LABELS.items()]}
