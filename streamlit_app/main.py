"""
EU Medical Sales Lead Agent – Streamlit Frontend
Connects to FastAPI backend for LangGraph agent & workflow execution.
"""

import json
import os

import httpx
import streamlit as st

API_BASE = os.getenv("API_BASE_URL", "http://localhost:8000")

st.set_page_config(
    page_title="EU Medical Sales Lead Agent",
    page_icon="🏥",
    layout="wide",
)

st.title("🏥 EU Medical Sales Lead Mining System")
st.caption("LangGraph + FastAPI + Streamlit | ReAct · MCP · RAG · Harness")


@st.cache_data(ttl=30)
def api_get(path: str):
    with httpx.Client(timeout=120.0) as client:
        r = client.get(f"{API_BASE}{path}")
        r.raise_for_status()
        return r.json()


def api_post(path: str, payload: dict):
    with httpx.Client(timeout=120.0) as client:
        r = client.post(f"{API_BASE}{path}", json=payload)
        r.raise_for_status()
        return r.json()


def check_api():
    try:
        return api_get("/health")
    except Exception as e:
        st.error(f"Cannot reach API at {API_BASE}. Start backend: `uvicorn app.main:app --reload`")
        st.code(str(e))
        return None


health = check_api()
if health:
    st.sidebar.success(f"API online · LLM: **{health['llm_mode']}** · Tools: {health['mcp_tools']} · Skills: {health['skills']}")
else:
    st.stop()

tab_workflow, tab_agent, tab_rag, tab_learn = st.tabs(
    ["📊 Sales Workflow", "🤖 ReAct Agent", "📚 RAG Knowledge", "🎓 Architecture Guide"]
)

# ── Workflow Tab ──────────────────────────────────────────────
with tab_workflow:
    st.header("End-to-End Sales Workflow")
    st.markdown("LangGraph orchestrates 6 deterministic stages; **Lead Discovery** invokes the ReAct agent.")

    col1, col2 = st.columns(2)
    with col1:
        region = st.selectbox(
            "Target Region",
            ["Western Europe", "DACH", "Benelux", "Nordics", "Southern Europe", "UK & Ireland"],
        )
        hospital_level = st.selectbox("Hospital Level", ["tertiary", "university"])
    with col2:
        budget_range = st.selectbox("Budget Range", ["50k-100k EUR", "100k-500k EUR", "500k-1M EUR"])
        decision_cycle = st.selectbox("Decision Cycle", ["within 1 month", "within 3 months", "within 6 months"])

    keywords = st.multiselect(
        "Specialty Keywords",
        ["surgery", "robotics", "oncology", "cardiology", "orthopedics"],
        default=["surgery", "robotics"],
    )

    if st.button("🚀 Run Full Workflow", type="primary", use_container_width=True):
        with st.spinner("Executing LangGraph workflow..."):
            result = api_post(
                "/api/workflow/run",
                {
                    "criteria": {
                        "region": region,
                        "hospital_level": hospital_level,
                        "budget_range": budget_range,
                        "decision_cycle": decision_cycle,
                        "keywords": keywords,
                    }
                },
            )

        st.success(f"Completed {result['completed_stages']}/{result['total_stages']} stages · Status: **{result['final_status']}**")
        if result.get("deal_value_eur"):
            st.metric("Estimated Deal Value", f"€{result['deal_value_eur']:,}")

        for stage in result["stages"]:
            stage_id = stage["stage"]
            with st.expander(f"📍 {stage_id.replace('_', ' ').title()} — {stage['status']}", expanded=stage_id == "lead_discovery"):
                st.write(stage["output"])
                if stage.get("agent_details"):
                    st.markdown("**Agent ReAct trace:**")
                    for step in stage["agent_details"]["steps"]:
                        st.markdown(f"**Turn {step['turn']}** · `{step.get('action', {}).get('name', 'N/A')}`")
                        st.caption(step.get("thought", "")[:200])
                        if step.get("hallucination_flags"):
                            st.warning(f"⚠️ Hallucination flags: {step['hallucination_flags']}")

# ── Agent Tab ─────────────────────────────────────────────────
with tab_agent:
    st.header("ReAct Agent Loop")
    st.markdown("Observe **Reason → Act → Execute → Check → Reflect** cycle powered by LangGraph.")

    goal = st.text_area(
        "Agent Goal",
        value="Find university hospitals in DACH with robotics budget > 200k EUR and identify decision-makers",
        height=80,
    )
    max_turns = st.slider("Max Turns", 3, 15, 8)

    if st.button("▶️ Run Agent", type="primary"):
        with st.spinner("Running ReAct loop..."):
            result = api_post("/api/agent/run", {"goal": goal, "max_turns": max_turns})

        st.metric("Turns Used", result["turns_used"])
        st.subheader("Final Answer")
        st.info(result.get("final_answer", "No final answer"))

        st.subheader("Step-by-Step Trace")
        for step in result["steps"]:
            action = step.get("action") or {}
            with st.container(border=True):
                c1, c2, c3 = st.columns([1, 2, 1])
                c1.markdown(f"**Turn {step['turn']}**")
                c2.markdown(f"`{action.get('type', '?')}` → **{action.get('name', 'N/A')}**")
                score = step.get("hallucination_score")
                if score is not None:
                    c3.markdown(f"🛡️ {score:.2f}")

                st.markdown("**Thought**")
                st.text(step.get("thought", "")[:500])
                st.markdown("**Observation**")
                obs = step.get("observation")
                if isinstance(obs, (dict, list)):
                    st.json(obs)
                else:
                    st.text(str(obs)[:500])
                if step.get("hallucination_flags"):
                    st.warning(f"Hallucination flags: {', '.join(step['hallucination_flags'])}")

        if result.get("memory"):
            with st.expander("Agent Memory"):
                st.json(result["memory"])

# ── RAG Tab ───────────────────────────────────────────────────
with tab_rag:
    st.header("RAG Knowledge Retrieval")
    st.markdown("Query EU hospital database and industry reports for grounded context.")

    query = st.text_input("Query", value="MDR compliance requirements for German hospital procurement")
    top_k = st.slider("Top K results", 1, 5, 3)

    if st.button("🔍 Retrieve", type="primary"):
        with st.spinner("Retrieving..."):
            result = api_post("/api/rag/query", {"query": query, "top_k": top_k})

        st.subheader("Retrieved Context")
        st.text_area("Context for LLM", result["context"], height=150)

        st.subheader("Documents")
        for doc in result["results"]:
            with st.expander(f"{doc['id']} (score: {doc.get('score', 0)})"):
                st.write(doc["text"])
                if doc.get("metadata"):
                    st.json(doc["metadata"])

# ── Learning Tab ──────────────────────────────────────────────
with tab_learn:
    st.header("Architecture & Agent Concepts")
    st.markdown("""
This project maps interview-relevant concepts to concrete code:

| Concept | Implementation | File |
|---------|---------------|------|
| **ReAct Loop** | LangGraph nodes: reason → act → execute → check → reflect | `app/graph/agent.py` |
| **Tool Use** | MCP `call_tool()` for hospital search, contacts, budget | `app/mcp/server.py` |
| **MCP** | `list_tools`, `call_tool`, `get_resources` primitives | `app/mcp/server.py` |
| **Skills** | Reusable playbooks (cold call, demo, GDPR) | `app/skills/sales.py` |
| **Harness** | Rules + memory + context window + skill registry | `app/core/harness.py` |
| **Context Mgmt** | Sliding window (5 turns) + memory dict | `app/core/context.py` |
| **Hallucination Detection** | Rule-based grounding checks | `app/core/hallucination.py` |
| **RAG** | Keyword retriever over EU hospital KB | `app/rag/retriever.py` |
| **Workflow** | 6-stage LangGraph pipeline | `app/graph/workflow.py` |
| **API** | FastAPI REST endpoints | `app/main.py` |
| **UI** | Streamlit dashboard (this app) | `streamlit_app/main.py` |
    """)

    st.subheader("Request Flow")
    st.code("""
Streamlit UI  →  FastAPI  →  LangGraph
                  ↓
            Harness (rules, skills, context)
                  ↓
         MCP Tools / Skills / RAG / LLM
    """)

    st.subheader("Run Locally")
    st.code("""
# Terminal 1 – API
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000

# Terminal 2 – UI
streamlit run streamlit_app/main.py

# Optional: real LLM
cp .env.example .env
# Set OPENAI_API_KEY=sk-...
    """)

    with st.expander("View Harness Capabilities"):
        caps = api_get("/api/agent/capabilities")
        st.json(caps)

    with st.expander("Workflow Stages"):
        stages = api_get("/api/workflow/stages")
        st.json(stages)
