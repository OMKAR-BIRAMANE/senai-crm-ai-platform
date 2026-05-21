import asyncio
import json
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models import Email

router = APIRouter(tags=["WebSocket"])

@router.websocket("/ws/emails")
async def websocket_email_updates(websocket: WebSocket):
    await websocket.accept()
    last_count = -1

    try:
        while True:
            db: Session = SessionLocal()
            try:
                total = db.query(Email).count()
                latest = db.query(Email).order_by(Email.id.desc()).first()

                if total != last_count:
                    payload = {
                        "type": "email_stats_update",
                        "total": total,
                        "latest_email": {
                            "id": latest.id,
                            "message_id": latest.message_id,
                            "sender": latest.sender,
                            "subject": latest.subject,
                            "category": latest.category,
                            "urgency": latest.urgency,
                            "status": latest.status
                        } if latest else None
                    }

                    await websocket.send_text(json.dumps(payload, default=str))
                    last_count = total

            finally:
                db.close()

            await asyncio.sleep(3)

    except WebSocketDisconnect:
        print("WebSocket client disconnected.")
