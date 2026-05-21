from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Email, Action

router = APIRouter(prefix="/training-data", tags=["Human-in-the-Loop Training Data"])

@router.get("/approved-drafts")
def export_approved_drafts(db: Session = Depends(get_db)):
    actions = (
        db.query(Action)
        .filter(Action.is_approved == True)
        .all()
    )

    examples = []

    for action in actions:
        email = db.query(Email).filter(Email.id == action.email_id).first()

        if not email:
            continue

        examples.append({
            "input": {
                "message_id": email.message_id,
                "sender": email.sender,
                "subject": email.subject,
                "body": email.body,
                "category": email.category,
                "urgency": email.urgency,
                "sentiment_score": email.sentiment_score
            },
            "approved_output": {
                "action_type": action.action_type,
                "approved_reply": action.proposed_content,
                "approved_by": action.approved_by,
                "executed_at": action.executed_at
            },
            "training_use": "Can be used as supervised examples for prompt improvement or future fine-tuning."
        })

    return {
        "count": len(examples),
        "examples": examples
    }
