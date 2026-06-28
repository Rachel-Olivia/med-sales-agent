"""MCP Server – Model Context Protocol style tool & resource layer."""

from __future__ import annotations

import json
import random
from pathlib import Path
from typing import Any

from app.config import DATA_DIR, get_settings


class MCPServer:
    """Standardized connector exposing tools and read-only resources."""

    def __init__(self, name: str, data_source: dict[str, Any]) -> None:
        self.name = name
        self.data = data_source

    @classmethod
    def from_default_data(cls) -> "MCPServer":
        path = get_settings().hospital_data_path
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        return cls("EU Medical Data Source", data)

    def list_tools(self) -> list[dict[str, Any]]:
        return [
            {
                "name": "search_hospitals",
                "description": "Search EU hospitals by keywords, region, or country",
                "parameters": {"keywords": "list[str]", "region": "str", "country": "str"},
            },
            {
                "name": "get_contact",
                "description": "Get procurement decision-maker for a hospital",
                "parameters": {"hospital_name": "str"},
            },
            {
                "name": "get_budget_info",
                "description": "Retrieve capital budget and approval status",
                "parameters": {"hospital_name": "str"},
            },
            {
                "name": "evaluate_lead",
                "description": "Score lead quality and conversion probability",
                "parameters": {"hospital_name": "str"},
            },
        ]

    def get_resources(self) -> dict[str, Any]:
        return {
            "hospital_db": self.data.get("hospitals", []),
            "industry_reports": self.data.get("industry_reports", []),
        }

    def call_tool(self, tool_name: str, params: dict[str, Any]) -> Any:
        handlers = {
            "search_hospitals": self._search_hospitals,
            "get_contact": self._get_contact,
            "get_budget_info": self._get_budget,
            "evaluate_lead": self._evaluate_lead,
        }
        handler = handlers.get(tool_name)
        if not handler:
            return {"error": f"Unknown tool: {tool_name}"}
        return handler(params)

    def _search_hospitals(self, params: dict[str, Any]) -> list[dict[str, Any]]:
        keywords = [k.lower() for k in params.get("keywords", [])]
        region = params.get("region", "").lower()
        country = params.get("country", "").lower()

        results = []
        for hospital in self.data.get("hospitals", []):
            name = hospital.get("name", "").lower()
            specs = " ".join(hospital.get("specialties", [])).lower()
            haystack = f"{name} {specs} {hospital.get('region', '').lower()} {hospital.get('country', '').lower()}"

            if keywords and not all(kw in haystack for kw in keywords):
                continue
            if region and region not in hospital.get("region", "").lower():
                continue
            if country and country not in hospital.get("country", "").lower():
                continue
            results.append(hospital)

        return results[:5]

    def _get_contact(self, params: dict[str, Any]) -> dict[str, Any]:
        hospital = params.get("hospital_name", "Unknown Hospital")
        titles = [
            "Head of Medical Technology",
            "Chief of Surgery",
            "Procurement Director",
            "Clinical Engineering Manager",
        ]
        names = [
            "Dr. van Berg",
            "Prof. Müller",
            "Dr. Laurent",
            "Dr. Rossi",
            "Dr. Andersson",
        ]
        return {
            "hospital": hospital,
            "decision_maker": random.choice(names),
            "title": random.choice(titles),
            "phone": "+31-20-XXXX-XXXX",
            "email": f"procurement@{hospital.split()[0].lower()}.eu",
            "preferred_language": random.choice(["EN", "DE", "FR", "NL"]),
        }

    def _get_budget(self, params: dict[str, Any]) -> dict[str, Any]:
        return {
            "hospital": params.get("hospital_name", ""),
            "total_budget": random.randint(150_000, 4_500_000),
            "currency": "EUR",
            "approved": random.choice([True, False]),
            "fiscal_year": "2026",
            "tender_required": random.choice([True, False]),
        }

    def _evaluate_lead(self, params: dict[str, Any]) -> dict[str, Any]:
        rating = random.choices(["high", "medium", "low"], weights=[0.35, 0.45, 0.2])[0]
        return {
            "hospital": params.get("hospital_name", ""),
            "rating": rating,
            "conversion_probability_pct": random.randint(20, 90),
            "summary": f"Lead rating: {rating}",
        }
