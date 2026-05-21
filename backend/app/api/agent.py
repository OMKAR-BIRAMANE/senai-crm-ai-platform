from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Email
from app.services.rag_service import search_knowledge_base

router = APIRouter(prefix="/agent", tags=["Agent"])

@router.post("/dry-run/{email_id}")
def agent_dry_run(email_id: int, db: Session = Depends(get_db)):
    email = db.query(Email).filter(Email.id == email_id).first()

    if not email:
        raise HTTPException(status_code=404, detail="Email not found.")

    text = f"{email.subject} {email.body}".lower()

    trace = []

    trace.append({
        "thought": "I need to inspect the email category, urgency, and thread context before deciding.",
        "action": "read_email",
        "observation": f"Email subject is '{email.subject}'. Current urgency is {email.urgency}.",
        "next": "Search knowledge base for relevant policies."
    })

    rag_results = search_knowledge_base(f"{email.subject} {email.body}")

    trace.append({
        "thought": "The email may require policy-backed handling.",
        "action": "search_knowledge_base",
        "observation": f"Retrieved policy docs: {[r['source_doc'] for r in rag_results]}",
        "next": "Apply risk rules."
    })

    final_action = "Auto-Reply"
    priority = "Low"
    proposed_reply = "Thank you for reaching out. Our team will review and respond shortly."

    if "gdpr" in text or "article 20" in text:
        final_action = "Compliance Ticket + Legal Flag"
        priority = "Critical"
        proposed_reply = "Acknowledgement draft only: We have received your GDPR Article 20 data portability request and will route it to our compliance team. We will process it within the statutory 30-day window."

        trace.append({
            "thought": "This is a formal GDPR request. It has legal obligations.",
            "action": "flag_for_legal_and_create_compliance_ticket",
            "observation": "Compliance/legal escalation required. Generic auto-reply is not allowed.",
            "next": "Escalate to compliance team."
        })

    elif "2 btc" in text or "exfiltrated" in text or "dark web" in text:
        final_action = "Security Escalation"
        priority = "Critical"
        proposed_reply = None

        trace.append({
            "thought": "This is a ransomware/extortion threat.",
            "action": "escalate_to_security",
            "observation": "No auto-reply should be sent to attacker.",
            "next": "Notify security team immediately."
        })

    elif "legal" in text or "sla breach" in text or "renewal on hold" in text:
        final_action = "Legal Flag + Human Escalation"
        priority = "Critical"
        proposed_reply = "Holding reply draft: We understand the seriousness of the SLA concerns and renewal impact. We are escalating this internally to Customer Success, Support Leadership, and Legal for immediate review."

        trace.append({
            "thought": "This email includes legal and SLA escalation signals.",
            "action": "flag_for_legal",
            "observation": "Legal threat detected. Human review required.",
            "next": "Draft holding reply and escalate."
        })

    elif "g2" in text or "trustpilot" in text or "public review" in text:
        final_action = "Senior Support + PR Escalation"
        priority = "High"
        proposed_reply = "Holding reply draft: We are sorry for the delay and understand your frustration. We are escalating this to a senior support manager immediately and reviewing available resolution options."

        trace.append({
            "thought": "Customer is threatening public reviews, which is reputation-sensitive.",
            "action": "trigger_web_intelligence_and_escalate",
            "observation": "Public review threat found.",
            "next": "Escalate to senior support and PR."
        })

    else:
        trace.append({
            "thought": "No critical legal/security/compliance risk found.",
            "action": "draft_reply",
            "observation": "Safe to prepare a draft reply.",
            "next": "Wait for human approval if needed."
        })

    return {
        "email_id": email.id,
        "dry_run": True,
        "final_action": final_action,
        "priority": priority,
        "proposed_reply": proposed_reply,
        "reasoning_trace": trace,
        "rag_context": rag_results
    }