from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import AuditLog

router = APIRouter(prefix="/audit", tags=["Audit"])

@router.get("/{entity_type}/{entity_id}")
def get_audit_history(entity_type: str, entity_id: int, db: Session = Depends(get_db)):
    logs = (
        db.query(AuditLog)
        .filter(AuditLog.entity_type == entity_type, AuditLog.entity_id == entity_id)
        .order_by(AuditLog.timestamp.asc())
        .all()
    )

    return {
        "entity_type": entity_type,
        "entity_id": entity_id,
        "audit_history": [
            {
                "id": log.id,
                "action": log.action,
                "performed_by": log.performed_by,
                "timestamp": log.timestamp,
                "diff": log.diff
            }
            for log in logs
        ]
    }
