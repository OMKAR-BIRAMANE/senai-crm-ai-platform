from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Email

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])

@router.get("/stats")
def dashboard_stats(db: Session = Depends(get_db)):
    total = db.query(Email).count()
    pending = db.query(Email).filter(Email.status == "Received").count()
    escalated = db.query(Email).filter(Email.status == "Escalated").count()
    spam = db.query(Email).filter(Email.category == "Spam").count()
    critical = db.query(Email).filter(Email.urgency == "Critical").count()
    replied = db.query(Email).filter(Email.status == "Replied").count()

    return {
        "total": total,
        "pending": pending,
        "replied": replied,
        "escalated": escalated,
        "critical": critical,
        "spam": spam
    }

@router.get("/emails")
def list_emails(db: Session = Depends(get_db)):
    emails = db.query(Email).order_by(Email.timestamp.desc()).all()

    return [
        {
            "id": email.id,
            "message_id": email.message_id,
            "sender": email.sender,
            "subject": email.subject,
            "timestamp": email.timestamp,
            "category": email.category,
            "urgency": email.urgency,
            "sentiment": email.sentiment,
            "sentiment_score": email.sentiment_score,
            "requires_human": email.requires_human,
            "status": email.status,
            "confidence": email.confidence
        }
        for email in emails
    ]