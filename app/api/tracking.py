import base64
from datetime import datetime, timezone
from uuid import UUID

from fastapi import APIRouter, Depends, Response
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.prospect import Prospect

router = APIRouter(tags=["tracking"])

# 1x1 transparent GIF
PIXEL_GIF = base64.b64decode(
    "R0lGODlhAQABAPAAAAAAAAAAACH5BAEAAAAALAAAAAABAAEAAAICRAEAOw=="
)


@router.get("/track/open/{prospect_id}")
def track_open(prospect_id: UUID, db: Session = Depends(get_db)):
    prospect = db.query(Prospect).filter(Prospect.id == prospect_id).first()
    if prospect and prospect.opened_at is None:
        prospect.opened_at = datetime.now(timezone.utc)
        if prospect.status not in {"replied"}:
            prospect.status = "opened"
        db.commit()
    return Response(content=PIXEL_GIF, media_type="image/gif")
