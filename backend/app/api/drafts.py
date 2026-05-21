from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime
from pydantic import BaseModel
from app.database import get_db
from app.models import Action, Email, AuditLog

router = APIRouter(prefix="/drafts", tags=["Drafts"])

class DraftUpdateRequest(BaseModel):
    proposed_content: str

@router.patch("/{draft_id}")
def edit_draft(draft_id: int, payload: DraftUpdateRequest, db: Session = Depends(get_db)):
    action = db.query(Action).filter(Action.id == draft_id).first()

    if not action:
        raise HTTPException(
            status_code=404,
            detail={
                "error_code": "DRAFT_NOT_FOUND",
                "message": "No draft/action found for the given id.",
                "details": {"draft_id": draft_id}
            }
        )

    old_content = action.proposed_content
    action.proposed_content = payload.proposed_content

    audit = AuditLog(
        entity_type="action",
        entity_id=action.id,
        action="draft_updated",
        performed_by="user",
        diff={
            "old_content": old_content,
            "new_content": payload.proposed_content
        }
    )

    db.add(audit)
    db.commit()

    return {
        "message": "Draft updated successfully.",
        "draft_id": action.id,
        "proposed_content": action.proposed_content
    }

@router.post("/{draft_id}/approve")
def approve_draft(draft_id: int, db: Session = Depends(get_db)):
    action = db.query(Action).filter(Action.id == draft_id).first()

    if not action:
        raise HTTPException(
            status_code=404,
            detail={
                "error_code": "DRAFT_NOT_FOUND",
                "message": "No draft/action found for the given id.",
                "details": {"draft_id": draft_id}
            }
        )

    action.is_approved = True
    action.executed_at = datetime.utcnow()

    email = db.query(Email).filter(Email.id == action.email_id).first()
    if email:
        email.status = "Replied"

    audit = AuditLog(
        entity_type="action",
        entity_id=action.id,
        action="draft_approved_and_sent",
        performed_by="user",
        diff={
            "email_id": action.email_id,
            "action_type": action.action_type
        }
    )

    db.add(audit)
    db.commit()

    return {
        "message": "Draft approved and marked as sent.",
        "draft_id": action.id,
        "email_id": action.email_id
    }
