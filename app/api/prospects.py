from datetime import datetime, timezone
from typing import List
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.deps import get_current_user
from app.models.campaign import Campaign
from app.models.prospect import Prospect
from app.models.user import User
from app.schemas.prospect import GeneratedEmailOut, ProspectCreate, ProspectOut, ProspectUpdate
from app.services.gmail_service import send_email
from app.services.openai_service import generate_cold_email

router = APIRouter(prefix="/campaigns/{id}/prospects", tags=["prospects"])


def _campaign_or_404(db: Session, user_id: UUID, campaign_id: UUID) -> Campaign:
    campaign = db.query(Campaign).filter(Campaign.id == campaign_id, Campaign.user_id == user_id).first()
    if not campaign:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Campaign not found")
    return campaign


def _prospect_or_404(db: Session, campaign_id: UUID, prospect_id: UUID) -> Prospect:
    prospect = (
        db.query(Prospect).filter(Prospect.id == prospect_id, Prospect.campaign_id == campaign_id).first()
    )
    if not prospect:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Prospect not found")
    return prospect


@router.post("", response_model=ProspectOut)
def create_prospect(
    id: UUID,
    payload: ProspectCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    _campaign_or_404(db, current_user.id, id)
    prospect = Prospect(campaign_id=id, **payload.model_dump())
    db.add(prospect)
    db.commit()
    db.refresh(prospect)
    return prospect


@router.post("/{pid}/generate-email", response_model=GeneratedEmailOut)
def generate_email(
    id: UUID, pid: UUID, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)
):
    campaign = _campaign_or_404(db, current_user.id, id)
    prospect = _prospect_or_404(db, id, pid)
    try:
        generated = generate_cold_email(
            job_title=campaign.target_title,
            company_name=prospect.company_name,
            industry=campaign.target_industry,
            pain_statement=campaign.pain_statement,
            personal_detail=prospect.personal_detail,
        )
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc)) from exc
    prospect.generated_subject = generated["subject"]
    prospect.generated_body = generated["body"]
    prospect.status = "generated"
    db.commit()
    return GeneratedEmailOut(**generated)


@router.put("/{pid}", response_model=ProspectOut)
def update_prospect(
    id: UUID,
    pid: UUID,
    payload: ProspectUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    _campaign_or_404(db, current_user.id, id)
    prospect = _prospect_or_404(db, id, pid)
    for field, value in payload.model_dump(exclude_none=True).items():
        setattr(prospect, field, value)
    db.commit()
    db.refresh(prospect)
    return prospect


@router.post("/{pid}/send", response_model=ProspectOut)
def send_prospect_email(
    id: UUID, pid: UUID, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)
):
    _campaign_or_404(db, current_user.id, id)
    prospect = _prospect_or_404(db, id, pid)
    if not current_user.gmail_refresh_token:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Gmail not connected")
    subject = prospect.generated_subject or "Quick idea for your team"
    body = prospect.user_edited_body or prospect.generated_body
    if not body:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No email body to send")
    tracking_url = f"{settings.app_base_url}/track/open/{prospect.id}"
    try:
        send_email(
            current_user.gmail_refresh_token,
            prospect.email,
            subject,
            body,
            tracking_pixel_url=tracking_url,
        )
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc)) from exc
    prospect.sent_at = datetime.now(timezone.utc)
    prospect.status = "sent"
    db.commit()
    db.refresh(prospect)
    return prospect


@router.get("", response_model=List[ProspectOut])
def list_prospects(id: UUID, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    _campaign_or_404(db, current_user.id, id)
    return (
        db.query(Prospect)
        .filter(Prospect.campaign_id == id)
        .order_by(Prospect.created_at.desc())
        .all()
    )
