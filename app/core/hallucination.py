"""Hallucination detection – lightweight grounding checks for agent outputs."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any

from app.config import get_settings


@dataclass
class HallucinationResult:
    score: float
    flags: list[str]
    is_safe: bool


class HallucinationDetector:
  """Rule-based grounding against known hospital DB and sales rules."""

  FABRICATION_PATTERNS = [
      r"100%\s*guaranteed",
      r"guaranteed\s*cure",
      r"no\s*side\s*effects",
      r"cheapest\s*in\s*(eu|europe)",
      r"fda\s*approved(?!\s*and\s*ce)",  # EU context should mention CE/MDR
  ]

  def __init__(self, known_hospitals: list[str] | None = None) -> None:
      self.known_hospitals = {h.lower() for h in (known_hospitals or [])}
      self.threshold = get_settings().hallucination_threshold

  def check_observation(self, observation: Any, action_name: str = "") -> HallucinationResult:
      flags: list[str] = []
      text = str(observation)

      for pattern in self.FABRICATION_PATTERNS:
          if re.search(pattern, text, re.IGNORECASE):
              flags.append(f"unverified_claim:{pattern}")

      if action_name == "get_contact" and isinstance(observation, dict):
          hospital = observation.get("hospital", "")
          if hospital and hospital.lower() not in self.known_hospitals:
              flags.append("unknown_hospital_contact")

      if isinstance(observation, dict) and observation.get("total_budget", 0) > 10_000_000:
          flags.append("budget_exceeds_typical_eu_range")

      score = min(1.0, len(flags) * 0.25 + (0.1 if "error" in text.lower() else 0))
      return HallucinationResult(score=score, flags=flags, is_safe=score < self.threshold)

  def check_text(self, text: str) -> HallucinationResult:
      return self.check_observation(text)
