from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Contact, Email

router = APIRouter(prefix="/contacts", tags=["Contacts"])

@router.get("/{email}")
def get_contact(email: str, db: Session = Depends(get_db)):
    contact = db.query(Contact).filter(Contact.email == email).first()

    if not contact:
        raise HTTPException(status_code=404, detail="Contact not found.")

    open_threads = (
        db.query(Email.external_thread_id)
        .filter(Email.sender == email)
        .distinct()
        .count()
    )

    return {
        "email": contact.email,
        "name": contact.name,
        "company": contact.company,
        "status": contact.status,
        "account_value": contact.account_value,
        "churn_risk_score": contact.churn_risk_score,
        "last_contact_at": contact.last_contact_at,
        "open_threads": open_threads
    }

@router.patch("/{email}/status")
def update_contact_status(email: str, status: str, db: Session = Depends(get_db)):
    contact = db.query(Contact).filter(Contact.email == email).first()

    if not contact:
        raise HTTPException(status_code=404, detail="Contact not found.")

    contact.status = status
    db.commit()

    return {
        "message": "Contact status updated.",
        "email": email,
        "status": status
    }