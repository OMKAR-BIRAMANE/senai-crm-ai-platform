from fastapi import APIRouter, Query
from app.services.rag_service import seed_knowledge_base, search_knowledge_base

router = APIRouter(prefix="/rag", tags=["RAG"])

@router.post("/seed")
def seed_rag():
    return seed_knowledge_base()

@router.get("/search")
def rag_search(q: str = Query(...)):
    results = search_knowledge_base(q)
    return {
        "query": q,
        "results": results
    }