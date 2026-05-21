from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime

class EmailIngestRequest(BaseModel):
    message_id: str
    sender: str
    subject: Optional[str] = ""
    body: Optional[str] = ""
    timestamp: datetime
    thread_id: str

class ErrorEnvelope(BaseModel):
    error_code: str
    message: str
    details: Optional[Dict[str, Any]] = None

class IngestResponse(BaseModel):
    status: str
    message: str
    email_id: Optional[int] = None
    job_id: Optional[int] = None

class ClassificationResult(BaseModel):
    category: str
    sentiment: str
    sentiment_score: float
    urgency: str
    requires_human: bool
    escalation_reason: Optional[str]
    suggested_reply: Optional[str]
    confidence: float
    detected_entities: Dict[str, List[str]]
    policy_sources_used: List[str] = []

class ReasoningStep(BaseModel):
    thought: str
    action: str
    observation: str
    next: str