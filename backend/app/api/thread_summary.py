from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Email

router = APIRouter(prefix="/threads", tags=["Thread Summaries"])

def build_simple_thread_summary(emails):
    if not emails:
        return "No emails found in this thread."

    first = emails[0]
    last = emails[-1]

    negative_count = sum(1 for e in emails if (e.sentiment_score or 0) < -0.4)
    critical_count = sum(1 for e in emails if e.urgency == "Critical")
    escalated_count = sum(1 for e in emails if e.status == "Escalated")

    summary = (
        f"This thread started with '{first.subject}' from {first.sender} and contains "
        f"{len(emails)} email(s). The latest message is '{last.subject}' with category "
        f"{last.category}, urgency {last.urgency}, and status {last.status}. "
        f"The thread has {negative_count} negative message(s), {critical_count} critical message(s), "
        f"and {escalated_count} escalated message(s), so it should be reviewed according to its risk level."
    )

    return summary

@router.get("/{contact_email}/summary")
def get_contact_thread_summary(contact_email: str, db: Session = Depends(get_db)):
    emails = (
        db.query(Email)
        .filter(Email.sender == contact_email)
        .order_by(Email.timestamp.asc())
        .all()
    )

    if not emails:
        raise HTTPException(
            status_code=404,
            detail={
                "error_code": "THREAD_NOT_FOUND",
                "message": "No thread emails found for this contact.",
                "details": {"contact_email": contact_email}
            }
        )

    return {
        "contact_email": contact_email,
        "email_count": len(emails),
        "summary": build_simple_thread_summary(emails),
        "latest_status": emails[-1].status,
        "latest_urgency": emails[-1].urgency
    }
