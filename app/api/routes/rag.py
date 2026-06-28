from fastapi import APIRouter

from app.models.schemas import RAGQueryRequest, RAGQueryResponse
from app.rag.retriever import SimpleRAGRetriever

router = APIRouter()
_retriever = SimpleRAGRetriever()


@router.post("/query", response_model=RAGQueryResponse)
def rag_query(request: RAGQueryRequest):
    results = _retriever.retrieve(request.query, top_k=request.top_k)
    context = _retriever.build_context(request.query, top_k=request.top_k)
    return RAGQueryResponse(query=request.query, results=results, context=context)
