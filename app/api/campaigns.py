from typing import List
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.deps import get_current_user
from app.models.campaign import Campaign
from app.models.prospect import Prospect
from app.models.user import User
from app.schemas.campaign import CampaignCreate, CampaignCreated, CampaignOut, CampaignWithStats
from app.services.stats_service import compute_campaign_stats

router = APIRouter(prefix="/campaigns", tags=["campaigns"])


def _campaign_or_404(db: Session, user_id: UUID, campaign_id: UUID) -> Campaign:
    campaign = db.query(Campaign).filter(Campaign.id == campaign_id, Campaign.user_id == user_id).first()
    if not campaign:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Campaign not found")
    return campaign


@router.post("", response_model=CampaignCreated)
def create_campaign(
    payload: CampaignCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    campaign = Campaign(user_id=current_user.id, **payload.model_dump())
    db.add(campaign)
    db.commit()
    db.refresh(campaign)
    return CampaignCreated(campaign_id=campaign.id, ends_at=campaign.ends_at)


@router.get("", response_model=List[CampaignWithStats])
def list_campaigns(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    campaigns = (
        db.query(Campaign)
        .filter(Campaign.user_id == current_user.id)
        .order_by(Campaign.created_at.desc())
        .all()
    )
    result = []
    for campaign in campaigns:
        prospects = db.query(Prospect).filter(Prospect.campaign_id == campaign.id).all()
        stats = compute_campaign_stats(campaign, prospects)
        result.append(CampaignWithStats(**CampaignOut.model_validate(campaign).model_dump(), **stats))
    return result


@router.get("/{id}", response_model=CampaignWithStats)
def get_campaign(id: UUID, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    campaign = _campaign_or_404(db, current_user.id, id)
    prospects = db.query(Prospect).filter(Prospect.campaign_id == campaign.id).all()
    stats = compute_campaign_stats(campaign, prospects)
    return CampaignWithStats(**CampaignOut.model_validate(campaign).model_dump(), **stats)
