"""LangGraph ReAct agent – Reason → Act → Execute → Check → (Reflect) loop."""

from __future__ import annotations

from langgraph.graph import END, StateGraph

from app.core.harness import AgentHarness
from app.graph.nodes import (
    make_act_node,
    make_check_termination_node,
    make_execute_node,
    make_reason_node,
    make_reflect_node,
    route_after_check,
)
from app.graph.state import AgentState
from app.models.schemas import AgentRunResponse, AgentStep, AgentAction, ActionType


def build_agent_graph(harness: AgentHarness | None = None):
    harness = harness or AgentHarness()

    graph = StateGraph(AgentState)

    graph.add_node("reason", make_reason_node(harness))
    graph.add_node("act", make_act_node(harness))
    graph.add_node("execute", make_execute_node(harness))
    graph.add_node("reflect", make_reflect_node(harness))
    graph.add_node("check", make_check_termination_node(harness))

    graph.set_entry_point("reason")
    graph.add_edge("reason", "act")
    graph.add_edge("act", "execute")
    graph.add_edge("execute", "check")
    graph.add_conditional_edges("check", route_after_check, {"reason": "reason", "reflect": "reflect", "end": END})
    graph.add_edge("reflect", "reason")

    return graph.compile(), harness


def run_agent(goal: str, max_turns: int | None = None) -> AgentRunResponse:
    harness = AgentHarness()
    if max_turns:
        harness.max_turns = max_turns

    app, harness = build_agent_graph(harness)

    initial_state: AgentState = {
        "goal": goal,
        "turn": 0,
        "max_turns": harness.max_turns,
        "thought": "",
        "action": {},
        "observation": None,
        "steps": [],
        "memory": {},
        "final_answer": None,
        "should_stop": False,
        "reflection": "",
    }

    final_state = app.invoke(initial_state)

    steps = []
    for s in final_state.get("steps", []):
        action_data = s.get("action", {})
        action = None
        if action_data:
            try:
                action = AgentAction(
                    type=ActionType(action_data.get("type", "tool")),
                    name=action_data.get("name", ""),
                    params=action_data.get("params", {}),
                    reasoning=action_data.get("reasoning", ""),
                )
            except ValueError:
                action = AgentAction(type=ActionType.TOOL, name=action_data.get("name", ""), params=action_data.get("params", {}))

        steps.append(
            AgentStep(
                turn=s["turn"],
                thought=s.get("thought", ""),
                action=action,
                observation=s.get("observation"),
                hallucination_score=s.get("hallucination_score"),
                hallucination_flags=s.get("hallucination_flags", []),
            )
        )

    return AgentRunResponse(
        goal=goal,
        steps=steps,
        final_answer=final_state.get("final_answer"),
        turns_used=final_state.get("turn", 0),
        memory=final_state.get("memory", {}),
    )
