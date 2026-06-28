"""Context management – sliding window + memory to mitigate context rot."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from app.config import get_settings


@dataclass
class ContextManager:
    max_window: int = field(default_factory=lambda: get_settings().context_window_size)
    context: list[dict[str, Any]] = field(default_factory=list)
    memory: dict[str, Any] = field(default_factory=dict)

    def append(self, thought: str, action: dict[str, Any], observation: Any) -> None:
        self.context.append(
            {
                "thought": thought[:200],
                "action": action,
                "observation": str(observation)[:300],
            }
        )
        if len(self.context) > self.max_window:
            self.context = self.context[-self.max_window :]

        if isinstance(observation, dict):
            self.memory.update(observation)

    def get_summary(self) -> str:
        if not self.context:
            return "No prior context."
        lines = []
        for i, item in enumerate(self.context, 1):
            action_name = item.get("action", {}).get("name", "unknown")
            lines.append(f"[{i}] {action_name}: {item.get('observation', '')[:80]}")
        return "\n".join(lines)

    def detect_repetition(self, window: int = 3) -> bool:
        if len(self.context) < window:
            return False
        recent = [c.get("action", {}).get("name") for c in self.context[-window:]]
        return len(set(recent)) == 1

    def reset(self) -> None:
        self.context.clear()
        self.memory.clear()
