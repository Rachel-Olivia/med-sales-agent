"""RAG layer – retrieval over EU market knowledge base."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from app.config import get_settings


class SimpleRAGRetriever:
    """
    Lightweight keyword RAG for learning purposes.
    Swap embeddings/FAISS when moving to production vector store.
    """

    def __init__(self, data_path: Path | None = None) -> None:
        path = data_path or get_settings().hospital_data_path
        with open(path, encoding="utf-8") as f:
            self.data = json.load(f)
        self.documents = self._build_documents()

    def _build_documents(self) -> list[dict[str, Any]]:
        docs: list[dict[str, Any]] = []

        for hospital in self.data.get("hospitals", []):
            docs.append(
                {
                    "id": f"hospital-{hospital['name']}",
                    "type": "hospital",
                    "text": (
                        f"{hospital['name']} in {hospital['city']}, {hospital['country']}. "
                        f"Region: {hospital['region']}. Level: {hospital['level']}. "
                        f"Beds: {hospital['beds']}. Specialties: {', '.join(hospital['specialties'])}. "
                        f"Procurement cycle: {hospital['procurement_cycle']}."
                    ),
                    "metadata": hospital,
                }
            )

        for report in self.data.get("industry_reports", []):
            docs.append(
                {
                    "id": report["id"],
                    "type": "report",
                    "text": f"{report['title']}. {report['summary']}",
                    "metadata": report,
                }
            )

        return docs

    def _score(self, query: str, text: str) -> float:
        query_tokens = set(query.lower().split())
        text_tokens = set(text.lower().split())
        if not query_tokens:
            return 0.0
        overlap = len(query_tokens & text_tokens)
        return overlap / len(query_tokens)

    def retrieve(self, query: str, top_k: int = 3) -> list[dict[str, Any]]:
        scored = []
        for doc in self.documents:
            score = self._score(query, doc["text"])
            if score > 0:
                scored.append({**doc, "score": round(score, 3)})

        scored.sort(key=lambda x: x["score"], reverse=True)
        return scored[:top_k]

    def build_context(self, query: str, top_k: int = 3) -> str:
        results = self.retrieve(query, top_k)
        if not results:
            return "No relevant documents found."
        return "\n\n".join(f"[{r['id']}] {r['text']}" for r in results)
