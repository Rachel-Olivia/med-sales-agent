"""FastAPI application entry point."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import agent, health, rag, workflow
from app.config import get_settings

app = FastAPI(
    title="EU Medical Sales Lead Agent API",
    description="LangGraph + FastAPI backend for EU medical device sales lead mining",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router, tags=["health"])
app.include_router(agent.router, prefix="/api/agent", tags=["agent"])
app.include_router(workflow.router, prefix="/api/workflow", tags=["workflow"])
app.include_router(rag.router, prefix="/api/rag", tags=["rag"])


@app.get("/")
def root():
    return {
        "service": "EU Medical Sales Lead Agent",
        "docs": "/docs",
        "architecture": "LangGraph + FastAPI + Streamlit",
    }
