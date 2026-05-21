from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import Base, engine

from app.api import (
    ingest,
    threads,
    dashboard,
    rag,
    agent,
    analytics,
    contacts,
    status,
    audit,
    intelligence,
    drafts,
    respond,
    thread_summary,
    churn,
    training_data,
    ws
)

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="SenAI Agentic CRM Intelligence Platform",
    description="AI-powered CRM email triage system using Gemini, RAG, and autonomous agents.",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(ingest.router)
app.include_router(threads.router)
app.include_router(dashboard.router)
app.include_router(rag.router)
app.include_router(agent.router)
app.include_router(analytics.router)
app.include_router(contacts.router)

# Newly added completion endpoints
app.include_router(status.router)
app.include_router(audit.router)
app.include_router(intelligence.router)
app.include_router(drafts.router)
app.include_router(respond.router)

app.include_router(thread_summary.router)
app.include_router(churn.router)
app.include_router(training_data.router)
app.include_router(ws.router)
@app.get("/")
def root():
    return {
        "message": "SenAI CRM Intelligence Platform is running",
        "llm_provider": "Gemini API with mock fallback",
        "docs": "/docs"
    }