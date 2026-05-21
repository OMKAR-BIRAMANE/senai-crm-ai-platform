from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.database import get_db
from app.models import Email

router = APIRouter(prefix="/analytics", tags=["Analytics"])

@router.get("/sentiment-trend")
def sentiment_trend(sender: str = Query(None), db: Session = Depends(get_db)):
    query = db.query(Email)

    if sender:
        query = query.filter(Email.sender == sender)

    emails = query.order_by(Email.timestamp.asc()).all()

    return [
        {
            "timestamp": email.timestamp,
            "sender": email.sender,
            "sentiment_score": email.sentiment_score,
            "category": email.category,
            "urgency": email.urgency
        }
        for email in emails
    ]

@router.get("/category-breakdown")
def category_breakdown(db: Session = Depends(get_db)):
    rows = (
        db.query(Email.category, func.count(Email.id))
        .group_by(Email.category)
        .all()
    )

    return [
        {
            "category": row[0],
            "count": row[1]
        }
        for row in rows
    ]