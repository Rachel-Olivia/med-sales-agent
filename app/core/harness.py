"""Agent Harness – Rules / Skills / MCP / Context / Hallucination integration."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Callable

from app.config import get_settings
from app.core.context import ContextManager
from app.core.hallucination import HallucinationDetector
from app.core.llm import BaseLLM, get_llm, parse_action_json
from app.mcp.server import MCPServer
from app.skills.sales import SalesSkill


class AgentHarness:
    """
    Runtime environment for the ReAct agent.
    Maps to Harness concept: persistent rules, skill registry, MCP tools, memory.
    """

    def __init__(
        self,
        llm: BaseLLM | None = None,
        mcp: MCPServer | None = None,
        rules_path: Path | None = None,
    ) -> None:
        self.llm = llm or get_llm()
        self.mcp = mcp or MCPServer.from_default_data()
        self.context_mgr = ContextManager()
        self.detector = HallucinationDetector(
            known_hospitals=[h["name"] for h in self.mcp.data.get("hospitals", [])]
        )
        self.rules = self._load_rules(rules_path)
        self.max_turns = get_settings().max_agent_turns

        self.skills: dict[str, Callable[..., str]] = {
            "cold_call": SalesSkill.cold_call_script,
            "demo": SalesSkill.demo_checklist,
            "competitor": SalesSkill.competitor_analysis,
            "follow_up": SalesSkill.follow_up_email,
            "gdpr_notice": SalesSkill.gdpr_compliance_notice,
        }

    def _load_rules(self, rules_path: Path | None) -> dict[str, Any]:
        return {
            "market": "European Union medical device sales",
            "compliance": ["GDPR", "MDR 2017/745", "CE marking required"],
            "sales_etiquette": "Always identify decision-maker before quoting",
            "security": "Never expose patient data or internal hospital records",
            "max_budget_eur": 5_000_000,
            "priorities": [
                "university hospitals",
                "budget > 100k EUR",
                "procurement within 3 months",
                "robotics/surgery specialty",
            ],
            "prohibited": [
                "Do not promise unapproved clinical outcomes",
                "Do not disparage competitors",
                "Do not fabricate reference customers",
                "Do not bypass tender processes in DACH",
            ],
        }

    def list_capabilities(self) -> dict[str, Any]:
        return {
            "rules": self.rules,
            "mcp_tools": self.mcp.list_tools(),
            "skills": list(self.skills.keys()),
        }

    def reason(self, goal: str, turn: int) -> str:
        prompt = f"""
You are an EU medical device sales agent using ReAct reasoning.

Goal: {goal}
Turn: {turn}/{self.max_turns}
Memory: {self.context_mgr.memory}
Recent context:
{self.context_mgr.get_summary()}

Available MCP tools: {[t['name'] for t in self.mcp.list_tools()]}
Available skills: {list(self.skills.keys())}
Rules (prohibited): {self.rules['prohibited']}

Analyze the situation and decide the next step. Respond with a JSON action:
{{"type": "tool|skill|finish", "name": "<name>", "params": {{}}, "reasoning": "<why>"}}
"""
        return self.llm.generate(prompt, {"goal": goal, "turn": turn, "memory": self.context_mgr.memory})

    def decide_action(self, thought: str, turn: int) -> dict[str, Any]:
        parsed = parse_action_json(thought)
        valid_tools = {t["name"] for t in self.mcp.list_tools()}
        if parsed and parsed.get("name"):
            action_type = parsed.get("type", "tool")
            name = parsed.get("name", "")
            if action_type == "skill" and name in self.skills:
                return parsed
            if action_type == "tool" and name in valid_tools:
                return parsed
            if action_type == "finish":
                return parsed

        # Fallback heuristic when LLM doesn't return valid JSON
        fallback_actions = [
            {"type": "tool", "name": "search_hospitals", "params": {"keywords": ["surgery"], "region": "DACH"}},
            {"type": "tool", "name": "get_contact", "params": {"hospital_name": "Amsterdam UMC"}},
            {"type": "skill", "name": "cold_call", "params": {"name": "Amsterdam UMC", "contact": "Dr. van Berg"}},
            {"type": "tool", "name": "get_budget_info", "params": {"hospital_name": "Karolinska University Hospital"}},
            {"type": "tool", "name": "evaluate_lead", "params": {"hospital_name": "Charité – Universitätsmedizin Berlin"}},
        ]
        action = fallback_actions[(turn - 1) % len(fallback_actions)]
        action["reasoning"] = "Fallback action – LLM output not parseable."
        return action

    def execute_action(self, action: dict[str, Any]) -> Any:
        action_type = action.get("type", "tool")
        name = action.get("name", "")
        params = action.get("params", {})

        if action_type == "finish":
            return action.get("params", {}).get("answer", "Task completed.")

        if action_type == "skill":
            if name in self.skills:
                return self.skills[name](**params) if params else self.skills[name]()
            return f"Skill '{name}' not found."

        if action_type == "tool":
            valid_tools = {t["name"] for t in self.mcp.list_tools()}
            if name not in valid_tools:
                return {"error": f"Unknown tool: {name}"}
            return self.mcp.call_tool(name, params)

        return "Unknown action type."

    def should_terminate(self, observation: Any, turn: int) -> bool:
        if turn >= self.max_turns:
            return True
        if isinstance(observation, str):
            if "lead rating: high" in observation.lower():
                return True
            if "task completed" in observation.lower():
                return True
        if isinstance(observation, dict):
            if observation.get("total_budget", 0) > 1_000_000:
                return True
            if observation.get("rating") == "high":
                return True
        return False

    def reflect(self) -> str | None:
        if not self.context_mgr.detect_repetition():
            return None
        self.rules["prohibited"].append("Avoid repeating the same tool 3 times in a row")
        return "Detected repetitive actions – strategy adjusted."

    def reset(self) -> None:
        self.context_mgr.reset()
