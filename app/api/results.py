from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.deps import get_current_user
from app.models.campaign import Campaign
from app.models.prospect import Prospect
from app.models.user import User
from app.schemas.results import ResultsOut
from app.services.stats_service import build_results_payload

router = APIRouter(prefix="/campaigns/{id}/results", tags=["results"])


@router.get("", response_model=ResultsOut)
def get_results(id: UUID, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    campaign = db.query(Campaign).filter(Campaign.id == id, Campaign.user_id == current_user.id).first()
    if not campaign:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Campaign not found")
    prospects = db.query(Prospect).filter(Prospect.campaign_id == id).all()
    return ResultsOut(**build_results_payload(prospects))
