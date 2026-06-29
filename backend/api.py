import os
from typing import Optional

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from agent import run_query
from filter import filter_hospitals

load_dotenv()

app = FastAPI(title="医疗销售助理 API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    question: str = Field(..., min_length=1, description="用户自然语言问题")
    use_agent: bool = Field(
        default=True,
        description="是否使用 LangChain Agent；为 false 时直接调用筛选工具",
    )


class ChatResponse(BaseModel):
    answer: str
    mode: str


class HealthResponse(BaseModel):
    status: str
    has_api_key: bool


@app.get("/health", response_model=HealthResponse)
def health_check() -> HealthResponse:
    return HealthResponse(
        status="ok",
        has_api_key=bool(os.getenv("GOOGLE_API_KEY")),
    )


@app.post("/api/chat", response_model=ChatResponse)
def chat(request: ChatRequest) -> ChatResponse:
    question = request.question.strip()
    if not question:
        raise HTTPException(status_code=400, detail="问题不能为空")

    try:
        if request.use_agent:
            if not os.getenv("GOOGLE_API_KEY"):
                raise HTTPException(
                    status_code=503,
                    detail="未配置 GOOGLE_API_KEY，请设置环境变量或改用 use_agent=false",
                )
            answer = run_query(question, verbose=False)
            mode = "agent"
        else:
            answer = filter_hospitals(question)
            mode = "filter"

        return ChatResponse(answer=answer, mode=mode)
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("api:app", host="0.0.0.0", port=8000, reload=True)
