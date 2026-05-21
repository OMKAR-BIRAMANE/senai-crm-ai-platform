import json
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime
from app.database import get_db
from app.models import Email, Thread, Contact, Action, AuditLog
from app.schemas import EmailIngestRequest
from app.services.heuristic_service import run_heuristics, clean_text
from app.services.rag_service import search_knowledge_base
from app.services.llm_service import classify_with_gemini

router = APIRouter(prefix="/api", tags=["Ingestion"])

def get_or_create_contact(db: Session, sender: str):
    contact = db.query(Contact).filter(Contact.email == sender).first()

    if contact:
        return contact

    name_part = sender.split("@")[0].replace(".", " ").title()
    company = sender.split("@")[1] if "@" in sender else "Unknown"

    contact = Contact(
        email=sender,
        name=name_part,
        company=company,
        status="Active",
        account_value=0.0,
        churn_risk_score=0.0,
        created_at=datetime.utcnow(),
        last_contact_at=datetime.utcnow()
    )

    db.add(contact)
    db.commit()
    db.refresh(contact)
    return contact

def get_or_create_thread(db: Session, payload: EmailIngestRequest):
    thread = db.query(Thread).filter(Thread.thread_id == payload.thread_id).first()

    if thread:
        thread.last_updated_at = payload.timestamp
        db.commit()
        return thread

    thread = Thread(
        thread_id=payload.thread_id,
        subject=payload.subject,
        sender_email=payload.sender,
        first_seen_at=payload.timestamp,
        last_updated_at=payload.timestamp,
        status="Open"
    )

    db.add(thread)
    db.commit()
    db.refresh(thread)
    return thread

def get_thread_history(db: Session, external_thread_id: str):
    emails = (
        db.query(Email)
        .filter(Email.external_thread_id == external_thread_id)
        .order_by(Email.timestamp.asc())
        .all()
    )

    return [
        {
            "message_id": email.message_id,
            "sender": email.sender,
            "subject": email.subject,
            "body": email.body,
            "timestamp": email.timestamp.isoformat()
        }
        for email in emails
    ]

@router.post("/ingest")
def ingest_email(payload: EmailIngestRequest, db: Session = Depends(get_db)):
    existing = db.query(Email).filter(Email.message_id == payload.message_id).first()

    if existing:
        return {
            "status": "duplicate",
            "message": "Email with this message_id already exists.",
            "email_id": existing.id,
            "job_id": existing.id
        }

    subject = clean_text(payload.subject)
    body = clean_text(payload.body)

    if not subject and not body:
        raise HTTPException(
            status_code=400,
            detail={
                "error_code": "EMPTY_EMAIL",
                "message": "Subject and body cannot both be empty.",
                "details": {
                    "message_id": payload.message_id
                }
            }
        )

    if len(body) > 10000:
        body = body[:10000]

    contact = get_or_create_contact(db, payload.sender)
    thread = get_or_create_thread(db, payload)

    heuristic = run_heuristics(payload.sender, subject, body)

    email = Email(
        thread_id_fk=thread.id,
        message_id=payload.message_id,
        external_thread_id=payload.thread_id,
        sender=payload.sender,
        subject=subject,
        body=body,
        timestamp=payload.timestamp,
        priority_score=heuristic["priority_score"],
        category=heuristic["category"],
        urgency=heuristic["urgency"],
        requires_human=False,
        confidence=0.0,
        status="Processing"
    )

    db.add(email)
    db.commit()
    db.refresh(email)

    contact.last_contact_at = payload.timestamp

    # Fast routes before LLM
    if heuristic["is_spam"]:
        email.category = "Spam"
        email.status = "Ignored"
        email.requires_human = False
        email.confidence = 0.95

        action = Action(
            email_id=email.id,
            action_type="Ignored",
            proposed_content="Spam detected by heuristic filter. No auto-reply sent.",
            agent_reasoning_log=[
                {
                    "thought": "Email matches spam keywords.",
                    "action": "mark_as_spam",
                    "observation": "Spam category assigned.",
                    "next": "Do not auto-reply."
                }
            ]
        )

        db.add(action)
        db.commit()

        return {
            "status": "processed",
            "message": "Spam email ignored.",
            "email_id": email.id,
            "job_id": email.id
        }

    if heuristic["is_internal"]:
        email.category = "Internal"
        email.status = "Ignored"
        email.requires_human = False
        email.confidence = 0.95
        db.commit()

        return {
            "status": "processed",
            "message": "Internal email routed separately.",
            "email_id": email.id,
            "job_id": email.id
        }

    if heuristic["is_security"]:
        email.category = "Legal"
        email.urgency = "Critical"
        email.requires_human = True
        email.status = "Escalated"
        email.confidence = 0.99

        action = Action(
            email_id=email.id,
            action_type="Escalate",
            proposed_content="Critical security threat. Escalated to security team. No auto-reply sent.",
            agent_reasoning_log=[
                {
                    "thought": "Email contains security threat keywords.",
                    "action": "escalate_to_security",
                    "observation": "Security incident detected.",
                    "next": "Do not reply to attacker."
                }
            ]
        )

        db.add(action)
        db.commit()

        return {
            "status": "processed",
            "message": "Critical security threat escalated.",
            "email_id": email.id,
            "job_id": email.id
        }

    query = f"{subject} {body}"
    rag_context = search_knowledge_base(query, top_k=3)

    thread_history = get_thread_history(db, payload.thread_id)

    contact_profile = {
        "email": contact.email,
        "name": contact.name,
        "company": contact.company,
        "status": contact.status,
        "account_value": contact.account_value,
        "churn_risk_score": contact.churn_risk_score
    }

    classification = classify_with_gemini(
        latest_email={
            "subject": subject,
            "body": body,
            "sender": payload.sender
        },
        thread_history=thread_history,
        rag_context=rag_context,
        contact_profile=contact_profile
    )

    email.category = classification["category"]
    email.sentiment = classification["sentiment"]
    email.sentiment_score = classification["sentiment_score"]
    email.urgency = classification["urgency"]
    email.requires_human = classification["requires_human"] or classification["confidence"] < 0.70
    email.confidence = classification["confidence"]
    email.raw_entities = classification["detected_entities"]

    if email.requires_human:
        email.status = "Escalated"
        thread.status = "Escalated"
        action_type = "Escalate"
    else:
        email.status = "Received"
        action_type = "Auto-Reply"

    action = Action(
        email_id=email.id,
        action_type=action_type,
        proposed_content=classification.get("suggested_reply"),
        is_approved=False,
        agent_reasoning_log=[
            {
                "thought": "Email passed heuristic filtering and requires AI classification.",
                "action": "search_knowledge_base",
                "observation": f"Retrieved {len(rag_context)} policy chunks.",
                "next": "Send full thread and RAG context to Gemini."
            },
            {
                "thought": "Gemini returned structured classification.",
                "action": "classify_email",
                "observation": f"Category={email.category}, Urgency={email.urgency}, Confidence={email.confidence}",
                "next": "Create draft or escalate based on risk rules."
            }
        ]
    )

    audit = AuditLog(
        entity_type="email",
        entity_id=email.id,
        action="ingested_and_classified",
        performed_by="agent",
        diff={
            "category": email.category,
            "urgency": email.urgency,
            "requires_human": email.requires_human
        }
    )

    db.add(action)
    db.add(audit)
    db.commit()

    return {
        "status": "processed",
        "message": "Email ingested and classified.",
        "email_id": email.id,
        "job_id": email.id
    }