"""LLM layer – supports OpenAI or mock fallback for learning/demo."""

from __future__ import annotations

import json
import random
import time
from abc import ABC, abstractmethod
from typing import Any

from app.config import get_settings


class BaseLLM(ABC):
    @abstractmethod
    def generate(self, prompt: str, context: dict[str, Any] | None = None) -> str:
        ...


class MockLLM(BaseLLM):
    """Deterministic-enough mock for offline learning without API keys."""

    def generate(self, prompt: str, context: dict[str, Any] | None = None) -> str:
        context = context or {}
        time.sleep(0.15)

        if "analyze hospital" in prompt.lower() or "分析医院" in prompt:
            return self._analyze_hospital(context)
        if "next action" in prompt.lower() or "下一步" in prompt:
            return self._suggest_action(context)
        if "evaluate lead" in prompt.lower() or "评估线索" in prompt:
            return self._evaluate_lead(context)
        if "json" in prompt.lower() and "action" in prompt.lower():
            return self._structured_action(context)
        if "needs" in prompt.lower() or "需求" in prompt:
            return "Key needs: improve surgical efficiency, reduce complications, MDR-compliant robotics platform."
        if "solution" in prompt.lower() or "方案" in prompt:
            return "Recommend modular surgical robot X-Series with EU MDR certification and flexible leasing."
        return "Continue gathering information and validate against CRM data."

    def _structured_action(self, context: dict[str, Any]) -> str:
        turn = context.get("turn", 1)
        actions = [
            {"type": "tool", "name": "search_hospitals", "params": {"keywords": ["university"], "region": "DACH"}},
            {"type": "tool", "name": "get_contact", "params": {"hospital_name": "Charité – Universitätsmedizin Berlin"}},
            {"type": "tool", "name": "get_budget_info", "params": {"hospital_name": "Amsterdam UMC"}},
            {"type": "skill", "name": "cold_call", "params": {"name": "Amsterdam UMC", "contact": "Dr. van Berg"}},
            {"type": "skill", "name": "demo", "params": {}},
            {"type": "tool", "name": "evaluate_lead", "params": {"hospital_name": "Karolinska University Hospital"}},
        ]
        action = actions[(turn - 1) % len(actions)]
        return json.dumps({**action, "reasoning": f"Turn {turn}: progressing ReAct loop toward goal."})

    def _analyze_hospital(self, context: dict[str, Any]) -> str:
        hospitals = [
            "Charité – Universitätsmedizin Berlin",
            "Hôpital Européen Georges-Pompidou",
            "Karolinska University Hospital",
        ]
        name = context.get("hospital_name") or random.choice(hospitals)
        return (
            f"Analysis for {name}:\n"
            f"- Beds: {random.randint(500, 3000)}\n"
            f"- Annual surgeries: {random.randint(8000, 35000)}\n"
            f"- Budget status: {random.choice(['approved', 'pending committee', 'tender required'])}\n"
            f"- Decision cycle: {random.choice(['1-3 months', '3-6 months', '6-12 months'])}\n"
            f"- MDR compliance required: Yes"
        )

    def _suggest_action(self, context: dict[str, Any]) -> str:
        actions = [
            "Send product dossier (EN/DE/FR)",
            "Schedule clinical demo",
            "Contact department head",
            "Attend MEDICA trade fair",
            "Offer pilot program",
        ]
        return f"Suggested action: {random.choice(actions)}, priority: {random.choice(['high', 'medium', 'low'])}"

    def _evaluate_lead(self, context: dict[str, Any]) -> str:
        level = random.choices(["high", "medium", "low"], weights=[0.4, 0.4, 0.2])[0]
        return f"Lead rating: {level}, conversion probability: {random.randint(25, 88)}%"


class OpenAILLM(BaseLLM):
    def __init__(self) -> None:
        settings = get_settings()
        from langchain_openai import ChatOpenAI

        self._client = ChatOpenAI(
            model=settings.openai_model,
            api_key=settings.openai_api_key,
            temperature=0.3,
        )

    def generate(self, prompt: str, context: dict[str, Any] | None = None) -> str:
        messages = [{"role": "user", "content": prompt}]
        if context:
            messages.insert(0, {"role": "system", "content": f"Context: {json.dumps(context, default=str)}"})
        response = self._client.invoke(messages)
        return str(response.content)


def get_llm() -> BaseLLM:
    settings = get_settings()
    if settings.openai_api_key:
        return OpenAILLM()
    return MockLLM()


def parse_action_json(text: str) -> dict[str, Any] | None:
    """Extract JSON action block from LLM output (supports nested params)."""
    decoder = json.JSONDecoder()
    for i, ch in enumerate(text):
        if ch != "{":
            continue
        try:
            obj, _ = decoder.raw_decode(text[i:])
            if isinstance(obj, dict) and obj.get("name") and obj.get("type") in ("tool", "skill", "finish"):
                return obj
        except json.JSONDecodeError:
            continue
    return None
