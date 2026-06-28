"""LangGraph sales workflow – deterministic multi-stage pipeline with agent at discovery."""

from __future__ import annotations

import random
from typing import Any

from langgraph.graph import END, StateGraph

from app.core.llm import get_llm
from app.graph.agent import run_agent
from app.graph.state import WorkflowState
from app.models.schemas import (
    StageResult,
    TargetCriteria,
    WorkflowRunResponse,
    WorkflowStage,
    AgentRunResponse,
)


STAGES = [
    WorkflowStage.LEAD_DISCOVERY,
    WorkflowStage.NEEDS_ANALYSIS,
    WorkflowStage.SOLUTION_DESIGN,
    WorkflowStage.DEMO_SCHEDULING,
    WorkflowStage.NEGOTIATION,
    WorkflowStage.CLOSING,
]

STAGE_LABELS = {
    WorkflowStage.LEAD_DISCOVERY: "Lead Discovery",
    WorkflowStage.NEEDS_ANALYSIS: "Needs Analysis",
    WorkflowStage.SOLUTION_DESIGN: "Solution Design",
    WorkflowStage.DEMO_SCHEDULING: "Demo Scheduling",
    WorkflowStage.NEGOTIATION: "Negotiation",
    WorkflowStage.CLOSING: "Closing & Retention",
}


def _discover_leads(state: WorkflowState) -> dict[str, Any]:
    criteria = state["criteria"]
    goal = (
        f"Find EU hospitals matching: region={criteria.get('region')}, "
        f"level={criteria.get('hospital_level')}, budget={criteria.get('budget_range')}, "
        f"cycle={criteria.get('decision_cycle')}"
    )
    agent_result = run_agent(goal)
    result = StageResult(
        stage=WorkflowStage.LEAD_DISCOVERY,
        status="success",
        output=agent_result.final_answer,
        agent_details=agent_result,
    )
    stage_results = list(state.get("stage_results", []))
    stage_results.append(result.model_dump())
    return {
        "stage_results": stage_results,
        "agent_result": agent_result.model_dump(),
        "current_stage_index": state["current_stage_index"] + 1,
    }


def _analyze_needs(state: WorkflowState) -> dict[str, Any]:
    llm = get_llm()
    criteria = state["criteria"]
    needs = llm.generate(
        f"Analyze needs for EU hospital leads in {criteria.get('region')}",
        {"stage": "needs_analysis"},
    )
    result = StageResult(stage=WorkflowStage.NEEDS_ANALYSIS, status="success", output=needs)
    stage_results = list(state.get("stage_results", []))
    stage_results.append(result.model_dump())
    return {"stage_results": stage_results, "current_stage_index": state["current_stage_index"] + 1}


def _design_solution(state: WorkflowState) -> dict[str, Any]:
    llm = get_llm()
    needs = ""
    for sr in state.get("stage_results", []):
        if sr.get("stage") == WorkflowStage.NEEDS_ANALYSIS:
            needs = sr.get("output", "")
    solution = llm.generate(f"Design solution for needs: {needs}", {"stage": "solution"})
    result = StageResult(stage=WorkflowStage.SOLUTION_DESIGN, status="success", output=solution)
    stage_results = list(state.get("stage_results", []))
    stage_results.append(result.model_dump())
    return {"stage_results": stage_results, "current_stage_index": state["current_stage_index"] + 1}


def _schedule_demo(state: WorkflowState) -> dict[str, Any]:
    output = "Demo scheduled: Friday 14:00 CET – virtual session with clinical engineer"
    result = StageResult(stage=WorkflowStage.DEMO_SCHEDULING, status="success", output=output)
    stage_results = list(state.get("stage_results", []))
    stage_results.append(result.model_dump())
    return {"stage_results": stage_results, "current_stage_index": state["current_stage_index"] + 1}


def _negotiate(state: WorkflowState) -> dict[str, Any]:
    output = "Initial terms agreed – moving to contract review (leasing + MDR documentation package)"
    result = StageResult(stage=WorkflowStage.NEGOTIATION, status="success", output=output)
    stage_results = list(state.get("stage_results", []))
    stage_results.append(result.model_dump())
    return {"stage_results": stage_results, "current_stage_index": state["current_stage_index"] + 1}


def _close_deal(state: WorkflowState) -> dict[str, Any]:
    deal_value = random.randint(250_000, 2_500_000)
    output = f"Deal closed – estimated value €{deal_value:,}"
    result = StageResult(stage=WorkflowStage.CLOSING, status="closed", output=output)
    stage_results = list(state.get("stage_results", []))
    stage_results.append(result.model_dump())
    return {
        "stage_results": stage_results,
        "current_stage_index": state["current_stage_index"] + 1,
        "final_status": "closed",
        "deal_value_eur": deal_value,
    }


def _route_stage(state: WorkflowState) -> str:
    idx = state.get("current_stage_index", 0)
    if idx >= len(STAGES):
        return "end"
    return STAGES[idx].value


def build_workflow_graph():
    graph = StateGraph(WorkflowState)

    graph.add_node("lead_discovery", _discover_leads)
    graph.add_node("needs_analysis", _analyze_needs)
    graph.add_node("solution_design", _design_solution)
    graph.add_node("demo_scheduling", _schedule_demo)
    graph.add_node("negotiation", _negotiate)
    graph.add_node("closing", _close_deal)

    graph.set_entry_point("lead_discovery")

    for stage in STAGES[:-1]:
        next_stage = STAGES[STAGES.index(stage) + 1].value
        graph.add_edge(stage.value, next_stage)

    graph.add_edge("closing", END)

    return graph.compile()


def run_workflow(criteria: TargetCriteria) -> WorkflowRunResponse:
    app = build_workflow_graph()

    initial: WorkflowState = {
        "criteria": criteria.model_dump(),
        "current_stage_index": 0,
        "stage_results": [],
        "agent_result": {},
        "final_status": "in_progress",
        "deal_value_eur": None,
    }

    final = app.invoke(initial)
    stages = [StageResult(**s) for s in final.get("stage_results", [])]

    return WorkflowRunResponse(
        criteria=criteria,
        stages=stages,
        completed_stages=len(stages),
        total_stages=len(STAGES),
        final_status=final.get("final_status", "in_progress"),
        deal_value_eur=final.get("deal_value_eur"),
    )
