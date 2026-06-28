"""LangGraph node functions for ReAct agent loop."""

from __future__ import annotations

from typing import Any

from app.core.harness import AgentHarness
from app.models.schemas import AgentAction, ActionType


def make_reason_node(harness: AgentHarness):
    def reason_node(state: dict[str, Any]) -> dict[str, Any]:
        turn = state["turn"] + 1
        thought = harness.reason(state["goal"], turn)
        return {"turn": turn, "thought": thought}

    return reason_node


def make_act_node(harness: AgentHarness):
    def act_node(state: dict[str, Any]) -> dict[str, Any]:
        action = harness.decide_action(state["thought"], state["turn"])
        return {"action": action}

    return act_node


def make_execute_node(harness: AgentHarness):
    def execute_node(state: dict[str, Any]) -> dict[str, Any]:
        action = state["action"]
        observation = harness.execute_action(action)

        hallucination = harness.detector.check_observation(observation, action.get("name", ""))

        step = {
            "turn": state["turn"],
            "thought": state["thought"],
            "action": action,
            "observation": observation,
            "hallucination_score": hallucination.score,
            "hallucination_flags": hallucination.flags,
        }

        harness.context_mgr.append(state["thought"], action, observation)

        steps = list(state.get("steps", []))
        steps.append(step)

        return {
            "observation": observation,
            "steps": steps,
            "memory": dict(harness.context_mgr.memory),
        }

    return execute_node


def make_reflect_node(harness: AgentHarness):
    def reflect_node(state: dict[str, Any]) -> dict[str, Any]:
        reflection = harness.reflect() or ""
        return {"reflection": reflection}

    return reflect_node


def make_check_termination_node(harness: AgentHarness):
    def check_termination_node(state: dict[str, Any]) -> dict[str, Any]:
        should_stop = harness.should_terminate(state["observation"], state["turn"])
        final_answer = state["observation"] if should_stop else state.get("final_answer")
        return {"should_stop": should_stop, "final_answer": final_answer}

    return check_termination_node


def route_after_check(state: dict[str, Any]) -> str:
    if state.get("should_stop"):
        return "end"
    if state.get("turn", 0) % 3 == 0:
        return "reflect"
    return "reason"
