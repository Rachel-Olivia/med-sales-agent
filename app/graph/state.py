"""LangGraph shared state definitions."""

from __future__ import annotations

from typing import Any, TypedDict


class AgentState(TypedDict):
    goal: str
    turn: int
    max_turns: int
    thought: str
    action: dict[str, Any]
    observation: Any
    steps: list[dict[str, Any]]
    memory: dict[str, Any]
    final_answer: Any
    should_stop: bool
    reflection: str


class WorkflowState(TypedDict):
    criteria: dict[str, Any]
    current_stage_index: int
    stage_results: list[dict[str, Any]]
    agent_result: dict[str, Any]
    final_status: str
    deal_value_eur: int | None
