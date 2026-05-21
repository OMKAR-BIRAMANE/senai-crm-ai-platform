from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Email, Action

router = APIRouter(prefix="/threads", tags=["Threads"])

@router.get("/{contact_email}")
def get_threads_by_contact(contact_email: str, db: Session = Depends(get_db)):
    emails = (
        db.query(Email)
        .filter(Email.sender == contact_email)
        .order_by(Email.timestamp.asc())
        .all()
    )

    if not emails:
        raise HTTPException(status_code=404, detail="No emails found for this contact.")

    result = []

    for email in emails:
        actions = db.query(Action).filter(Action.email_id == email.id).all()

        result.append({
            "email": {
                "id": email.id,
                "message_id": email.message_id,
                "thread_id": email.external_thread_id,
                "sender": email.sender,
                "subject": email.subject,
                "body": email.body,
                "timestamp": email.timestamp,
                "category": email.category,
                "urgency": email.urgency,
                "sentiment": email.sentiment,
                "sentiment_score": email.sentiment_score,
                "status": email.status,
                "requires_human": email.requires_human
            },
            "actions": [
                {
                    "action_type": action.action_type,
                    "proposed_content": action.proposed_content,
                    "reasoning_log": action.agent_reasoning_log,
                    "is_approved": action.is_approved
                }
                for action in actions
            ]
        })

    return {
        "contact_email": contact_email,
        "thread": result
    }