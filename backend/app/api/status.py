from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Email

router = APIRouter(prefix="/api", tags=["Status"])

@router.get("/status/{job_id}")
def get_processing_status(job_id: int, db: Session = Depends(get_db)):
    email = db.query(Email).filter(Email.id == job_id).first()

    if not email:
        raise HTTPException(
            status_code=404,
            detail={
                "error_code": "JOB_NOT_FOUND",
                "message": "No email/job found for the given job_id.",
                "details": {"job_id": job_id}
            }
        )

    return {
        "job_id": email.id,
        "message_id": email.message_id,
        "status": email.status,
        "category": email.category,
        "urgency": email.urgency,
        "requires_human": email.requires_human,
        "confidence": email.confidence
    }
