# EU Medical Sales Lead Agent

LangGraph + FastAPI + Streamlit architecture for **EU medical device sales lead mining and customer follow-up**.

Built for learning end-to-end Agent/RAG concepts: ReAct, Tool Use, MCP, Harness, context management, and hallucination detection.

## Architecture

```
streamlit_app/          # Frontend dashboard
app/
  main.py               # FastAPI entry
  api/routes/           # REST endpoints
  graph/                # LangGraph agent & workflow
  core/                 # Harness, LLM, context, hallucination
  mcp/                  # MCP-style tool server
  skills/               # Sales playbooks
  rag/                  # Knowledge retrieval
  models/               # Pydantic schemas
data/                   # EU hospital & industry data
```

## Concepts Mapped

| Concept | Where |
|---------|-------|
| ReAct Loop | `app/graph/agent.py` + `app/graph/nodes.py` |
| Tool Use / MCP | `app/mcp/server.py` |
| Skills | `app/skills/sales.py` |
| Harness (rules, memory) | `app/core/harness.py` |
| Context Management | `app/core/context.py` |
| Hallucination Detection | `app/core/hallucination.py` |
| RAG | `app/rag/retriever.py` |
| Workflow Orchestration | `app/graph/workflow.py` |

## Quick Start

```bash
pip install -r requirements.txt

# Terminal 1 – Backend
uvicorn app.main:app --reload --port 8000

# Terminal 2 – Frontend
streamlit run streamlit_app/main.py
```

Open http://localhost:8501 for the dashboard, http://localhost:8000/docs for API docs.

## Optional: Real LLM

```bash
cp .env.example .env
# Edit OPENAI_API_KEY=sk-...
```

Without an API key, the system uses a **mock LLM** suitable for offline learning.

## API Endpoints

- `GET /health` – service status
- `POST /api/agent/run` – run ReAct agent
- `GET /api/agent/capabilities` – harness rules, tools, skills
- `POST /api/workflow/run` – full 6-stage sales workflow
- `POST /api/rag/query` – RAG retrieval over EU knowledge base

## EU Sales Focus

- Hospital data for Germany, France, Italy, Spain, Netherlands, Sweden, UK, Switzerland
- GDPR & MDR compliance skills
- Regional procurement patterns (DACH tender, Benelux fast cycle, etc.)
