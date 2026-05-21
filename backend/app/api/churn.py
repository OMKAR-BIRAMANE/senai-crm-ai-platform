from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from collections import defaultdict
from app.database import get_db
from app.models import Email, Contact

router = APIRouter(prefix="/analytics", tags=["Churn Risk"])

def calculate_churn_score(emails):
    score = 0

    negative_count = sum(1 for e in emails if (e.sentiment_score or 0) < -0.4)
    critical_count = sum(1 for e in emails if e.urgency == "Critical")
    high_count = sum(1 for e in emails if e.urgency == "High")
    escalated_count = sum(1 for e in emails if e.status == "Escalated")

    text_blob = " ".join([f"{e.subject} {e.body}" for e in emails]).lower()

    score += negative_count * 18
    score += critical_count * 25
    score += high_count * 12
    score += escalated_count * 15

    if "refund" in text_blob:
        score += 15
    if "cancel" in text_blob or "cancelling" in text_blob:
        score += 20
    if "public review" in text_blob or "trustpilot" in text_blob or "g2" in text_blob or "capterra" in text_blob:
        score += 25
    if "legal" in text_blob or "lawyer" in text_blob:
        score += 25
    if "renewal on hold" in text_blob:
        score += 25

    return min(score, 100)

@router.get("/churn-risk")
def get_churn_risk_accounts(db: Session = Depends(get_db)):
    emails = db.query(Email).all()
    grouped = defaultdict(list)

    for email in emails:
        grouped[email.sender].append(email)

    results = []

    for sender, sender_emails in grouped.items():
        score = calculate_churn_score(sender_emails)

        if score >= 40:
            sorted_emails = sorted(sender_emails, key=lambda e: e.timestamp)
            latest = sorted_emails[-1]
            contact = db.query(Contact).filter(Contact.email == sender).first()

            results.append({
                "sender": sender,
                "company": contact.company if contact else None,
                "churn_risk_score": score,
                "email_count": len(sender_emails),
                "latest_subject": latest.subject,
                "latest_urgency": latest.urgency,
                "recommended_action": (
                    "Escalate to Customer Success immediately"
                    if score >= 75 else
                    "Review by support manager"
                )
            })

    results.sort(key=lambda x: x["churn_risk_score"], reverse=True)

    return {
        "at_risk_count": len(results),
        "accounts": results
    }
