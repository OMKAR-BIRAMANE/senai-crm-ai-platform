from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime
from pydantic import BaseModel
from app.database import get_db
from app.models import Email, Action, AuditLog

router = APIRouter(prefix="/respond", tags=["Respond"])

class RespondRequest(BaseModel):
    body: str
    approved_by: str = "user"

@router.post("/{email_id}")
def respond_to_email(email_id: int, payload: RespondRequest, db: Session = Depends(get_db)):
    email = db.query(Email).filter(Email.id == email_id).first()

    if not email:
        raise HTTPException(
            status_code=404,
            detail={
                "error_code": "EMAIL_NOT_FOUND",
                "message": "No email found for the given email_id.",
                "details": {"email_id": email_id}
            }
        )

    if email.category in ["Spam", "Legal"] or email.urgency == "Critical":
        raise HTTPException(
            status_code=400,
            detail={
                "error_code": "REPLY_BLOCKED_BY_SAFETY_RULE",
                "message": "This email cannot be directly auto-replied because it is spam, legal, or critical.",
                "details": {
                    "category": email.category,
                    "urgency": email.urgency
                }
            }
        )

    action = Action(
        email_id=email.id,
        action_type="Auto-Reply",
        proposed_content=payload.body,
        is_approved=True,
        approved_by=payload.approved_by,
        executed_at=datetime.utcnow(),
        agent_reasoning_log=[
            {
                "thought": "User approved a response from the dashboard/API.",
                "action": "send_reply",
                "observation": "Email status updated to Replied.",
                "next": "Record audit log."
            }
        ]
    )

    email.status = "Replied"

    audit = AuditLog(
        entity_type="email",
        entity_id=email.id,
        action="manual_response_sent",
        performed_by=payload.approved_by,
        diff={"response_body": payload.body}
    )

    db.add(action)
    db.add(audit)
    db.commit()

    return {
        "message": "Reply recorded and email marked as Replied.",
        "email_id": email.id,
        "action_id": action.id
    }
